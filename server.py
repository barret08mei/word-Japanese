"""Python API and static server for the lesson 14 vocabulary quiz."""

from __future__ import annotations

import json
import mimetypes
import random
import threading
import uuid
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from vocabulary import VOCABULARY, normalize_answer


def public_word(word: dict) -> dict:
    return {key: word[key] for key in ("id", "term", "reading")}


class QuizStore:
    def __init__(self, words=None, shuffle=random.shuffle):
        self.words = words or VOCABULARY
        self.words_by_id = {word["id"]: word for word in self.words}
        self.shuffle = shuffle
        self.sessions = {}
        self.lock = threading.Lock()

    def create_round(self) -> dict:
        order = [word["id"] for word in self.words]
        self.shuffle(order)
        session_id = uuid.uuid4().hex
        with self.lock:
            self.sessions[session_id] = {"order": order, "index": 0, "correct": 0}
        return {
            "sessionId": session_id,
            "total": len(order),
            "position": 1,
            "question": public_word(self.words_by_id[order[0]]),
        }

    def answer(self, session_id: str, answer: str) -> dict:
        if not isinstance(answer, str) or not normalize_answer(answer):
            raise QuizError(422, "VALIDATION_ERROR", "请输入中文意思")

        with self.lock:
            session = self.sessions.get(session_id)
            if session is None:
                raise QuizError(404, "ROUND_NOT_FOUND", "这一轮不存在，请重新开始")
            if session["index"] >= len(session["order"]):
                raise QuizError(409, "ROUND_COMPLETE", "这一轮已经完成")

            word = self.words_by_id[session["order"][session["index"]]]
            accepted = {normalize_answer(candidate) for candidate in word["answers"]}
            is_correct = normalize_answer(answer) in accepted
            if is_correct:
                session["correct"] += 1
            session["index"] += 1

            is_complete = session["index"] == len(session["order"])
            result = {
                "isCorrect": is_correct,
                "correctAnswer": "／".join(word["answers"][:2]),
                "correctCount": session["correct"],
                "answeredCount": session["index"],
                "isComplete": is_complete,
            }
            if is_complete:
                total = len(session["order"])
                result["summary"] = {
                    "correct": session["correct"],
                    "total": total,
                    "accuracy": round(session["correct"] / total * 100),
                }
            else:
                next_word = self.words_by_id[session["order"][session["index"]]]
                result["nextQuestion"] = public_word(next_word)
                result["nextPosition"] = session["index"] + 1
            return result


class QuizError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


class QuizApplication:
    def __init__(self, store: QuizStore):
        self.store = store

    def handle(self, method: str, path: str, body: bytes) -> tuple[int, dict]:
        try:
            payload = json.loads(body or b"{}")
            if not isinstance(payload, dict):
                raise ValueError
        except (json.JSONDecodeError, ValueError):
            return self.error(400, "INVALID_JSON", "请求内容必须是 JSON 对象")

        try:
            if method == "POST" and path == "/api/rounds":
                return HTTPStatus.CREATED, self.store.create_round()
            if method == "POST" and path == "/api/answers":
                session_id = payload.get("sessionId")
                if not isinstance(session_id, str) or not session_id:
                    raise QuizError(422, "VALIDATION_ERROR", "缺少 sessionId")
                return HTTPStatus.OK, self.store.answer(session_id, payload.get("answer"))
            return self.error(404, "NOT_FOUND", "接口不存在")
        except QuizError as error:
            return self.error(error.status, error.code, error.message)

    @staticmethod
    def error(status: int, code: str, message: str) -> tuple[int, dict]:
        return status, {"error": {"code": code, "message": message}}


def create_app(store=None) -> QuizApplication:
    return QuizApplication(store or QuizStore())


APP = create_app()
DIST_DIR = Path(__file__).parent / "dist"


def resolve_static_path(url_path: str, dist_dir: Path) -> Path:
    if not url_path.startswith("/assets/"):
        return dist_dir / "index.html"
    candidate = (dist_dir / url_path.lstrip("/")).resolve()
    try:
        candidate.relative_to(dist_dir.resolve())
    except ValueError:
        return dist_dir / "index.html"
    return candidate


class RequestHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        status, payload = APP.handle("POST", urlparse(self.path).path, self.rfile.read(length))
        self.send_json(status, payload)

    def do_GET(self):
        path = urlparse(self.path).path
        requested = resolve_static_path(path, DIST_DIR)
        if not requested.is_file():
            requested = DIST_DIR / "index.html"
        if not requested.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "请先运行 npm run build")
            return
        content = requested.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mimetypes.guess_type(requested.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status: int, payload: dict):
        content = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")


if __name__ == "__main__":
    address = ("127.0.0.1", 8000)
    print(f"第14课单词测验：http://{address[0]}:{address[1]}")
    ThreadingHTTPServer(address, RequestHandler).serve_forever()
