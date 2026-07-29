import json
import unittest

from server import QuizStore, create_app, resolve_static_path
from vocabulary import VOCABULARY, normalize_answer


class VocabularyTests(unittest.TestCase):
    def test_vocabulary_ids_are_unique(self):
        ids = [word["id"] for word in VOCABULARY]
        self.assertEqual(len(ids), len(set(ids)))

    def test_normalize_answer_removes_common_punctuation_and_spaces(self):
        self.assertEqual(normalize_answer("  打 开！ "), "打开")


class QuizStoreTests(unittest.TestCase):
    def setUp(self):
        self.store = QuizStore(
            words=[
                {"id": "open", "term": "開けます", "reading": "あけます", "answers": ["打开", "开启"]},
                {"id": "wait", "term": "待ちます", "reading": "まちます", "answers": ["等待", "等"]},
            ],
            shuffle=lambda words: words.reverse(),
        )

    def test_round_contains_every_word_once(self):
        round_data = self.store.create_round()
        session = self.store.sessions[round_data["sessionId"]]
        self.assertEqual(session["order"], ["wait", "open"])
        self.assertEqual(len(session["order"]), len(set(session["order"])))

    def test_accepts_configured_chinese_synonym(self):
        round_data = self.store.create_round()
        result = self.store.answer(round_data["sessionId"], "等")
        self.assertTrue(result["isCorrect"])
        self.assertEqual(result["correctCount"], 1)

    def test_final_answer_returns_accuracy(self):
        round_data = self.store.create_round()
        session_id = round_data["sessionId"]
        self.store.answer(session_id, "错误")
        result = self.store.answer(session_id, "打开")
        self.assertTrue(result["isComplete"])
        self.assertEqual(result["summary"], {"correct": 1, "total": 2, "accuracy": 50})


class ApiTests(unittest.TestCase):
    def setUp(self):
        words = [{"id": "salt", "term": "塩", "reading": "しお", "answers": ["盐"]}]
        self.app = create_app(QuizStore(words=words, shuffle=lambda words: None))

    def request(self, method, path, payload=None):
        body = json.dumps(payload).encode() if payload is not None else b""
        return self.app.handle(method, path, body)

    def test_create_round_and_submit_answer(self):
        status, data = self.request("POST", "/api/rounds", {})
        self.assertEqual(status, 201)
        self.assertNotIn("answers", data["question"])

        status, result = self.request(
            "POST", "/api/answers", {"sessionId": data["sessionId"], "answer": "盐"}
        )
        self.assertEqual(status, 200)
        self.assertTrue(result["isCorrect"])
        self.assertEqual(result["summary"]["accuracy"], 100)

    def test_rejects_empty_answer(self):
        _, data = self.request("POST", "/api/rounds", {})
        status, result = self.request(
            "POST", "/api/answers", {"sessionId": data["sessionId"], "answer": "  "}
        )
        self.assertEqual(status, 422)
        self.assertEqual(result["error"]["code"], "VALIDATION_ERROR")


class StaticFileTests(unittest.TestCase):
    def test_path_traversal_falls_back_to_index(self):
        dist_dir = __import__("pathlib").Path("/tmp/quiz-dist")
        self.assertEqual(
            resolve_static_path("/../../etc/passwd", dist_dir),
            dist_dir / "index.html",
        )


if __name__ == "__main__":
    unittest.main()
