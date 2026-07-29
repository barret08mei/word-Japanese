import { useEffect, useRef, useState } from "react";

import { getSpeakableText, requestJson } from "./quiz";


function Mark({ correct }) {
  return (
    <span className="feedback-mark" aria-hidden="true">
      {correct ? "✓" : "×"}
    </span>
  );
}

function Summary({ summary, onRestart }) {
  const message = summary.accuracy >= 90
    ? "太棒了，这一课已经很熟练。"
    : summary.accuracy >= 70
      ? "掌握得不错，再练一轮会更稳。"
      : "慢慢来，把错词再过一遍吧。";

  return (
    <section className="summary" aria-labelledby="summary-title">
      <p className="eyebrow">ROUND COMPLETE</p>
      <h2 id="summary-title">一轮完成</h2>
      <div className="score-stamp" aria-label={`正确率 ${summary.accuracy}%`}>
        <strong>{summary.accuracy}</strong><span>%</span>
      </div>
      <p className="summary-count">
        答对 <strong>{summary.correct}</strong> 题，共 {summary.total} 题
      </p>
      <p className="summary-message">{message}</p>
      <button className="primary-button restart-button" type="button" onClick={onRestart}>
        再来一轮
        <span aria-hidden="true">↻</span>
      </button>
    </section>
  );
}

export default function App() {
  const [round, setRound] = useState(null);
  const [question, setQuestion] = useState(null);
  const [position, setPosition] = useState(1);
  const [answer, setAnswer] = useState("");
  const [feedback, setFeedback] = useState(null);
  const [summary, setSummary] = useState(null);
  const [correctCount, setCorrectCount] = useState(0);
  const [status, setStatus] = useState("loading");
  const [error, setError] = useState("");
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speechNotice, setSpeechNotice] = useState("");
  const [speechHasError, setSpeechHasError] = useState(false);
  const inputRef = useRef(null);

  async function startRound() {
    setStatus("loading");
    setError("");
    setSummary(null);
    setFeedback(null);
    setAnswer("");
    setCorrectCount(0);
    setIsSpeaking(false);
    setSpeechNotice("");
    setSpeechHasError(false);
    try {
      const data = await requestJson("/api/rounds", {
        method: "POST",
        body: "{}",
      });
      setRound(data);
      setQuestion(data.question);
      setPosition(data.position);
      setStatus("quiz");
    } catch (requestError) {
      setError(requestError.message);
      setStatus("error");
    }
  }

  useEffect(() => {
    startRound();
  }, []);

  useEffect(() => {
    if (status === "quiz" && !feedback) inputRef.current?.focus();
  }, [status, feedback, question]);

  useEffect(() => () => {
    window.speechSynthesis?.cancel();
  }, [question]);

  function playPronunciation() {
    if (!("speechSynthesis" in window) || !("SpeechSynthesisUtterance" in window)) {
      setSpeechNotice("当前浏览器不支持语音播放");
      setSpeechHasError(true);
      return;
    }

    const utterance = new SpeechSynthesisUtterance(getSpeakableText(question));
    const japaneseVoice = window.speechSynthesis
      .getVoices()
      .find((voice) => voice.lang.toLowerCase().startsWith("ja"));
    utterance.lang = "ja-JP";
    utterance.rate = 0.82;
    utterance.pitch = 1;
    if (japaneseVoice) utterance.voice = japaneseVoice;
    utterance.onstart = () => {
      setIsSpeaking(true);
      setSpeechHasError(false);
      setSpeechNotice("正在播放日语发音");
    };
    utterance.onend = () => {
      setIsSpeaking(false);
      setSpeechNotice("发音播放完毕");
    };
    utterance.onerror = (event) => {
      setIsSpeaking(false);
      if (event.error !== "canceled") {
        setSpeechNotice("无法播放发音，请检查设备声音设置");
        setSpeechHasError(true);
      }
    };

    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  }

  async function submitAnswer(event) {
    event.preventDefault();
    if (!answer.trim() || feedback || status === "submitting") return;
    setStatus("submitting");
    setError("");
    try {
      const result = await requestJson("/api/answers", {
        method: "POST",
        body: JSON.stringify({ sessionId: round.sessionId, answer }),
      });
      setFeedback(result);
      setCorrectCount(result.correctCount);
      setStatus("quiz");
    } catch (requestError) {
      setError(requestError.message);
      setStatus("quiz");
    }
  }

  function goNext() {
    if (feedback.isComplete) {
      setSummary(feedback.summary);
      setStatus("summary");
      return;
    }
    setQuestion(feedback.nextQuestion);
    setPosition(feedback.nextPosition);
    setFeedback(null);
    setAnswer("");
    setIsSpeaking(false);
    setSpeechNotice("");
    setSpeechHasError(false);
  }

  const answered = feedback ? position : position - 1;
  const progress = round ? Math.round((answered / round.total) * 100) : 0;

  return (
    <main className="page-shell">
      <header className="site-header">
        <div className="course-mark" aria-hidden="true">み</div>
        <div>
          <p className="course-name">大家的日本语 · 初级Ⅰ · 第2版</p>
          <h1>第14課 <span>单词测验</span></h1>
        </div>
      </header>

      <div className="rule" aria-hidden="true"><span /></div>

      {status === "loading" && (
        <section className="quiz-card loading-state" aria-live="polite" aria-busy="true">
          <div className="loading-line short" />
          <div className="loading-line long" />
          <p>正在洗牌出题…</p>
        </section>
      )}

      {status === "error" && (
        <section className="quiz-card error-state" role="alert">
          <span className="error-glyph" aria-hidden="true">!</span>
          <h2>暂时无法开始测验</h2>
          <p>{error}</p>
          <button className="primary-button" type="button" onClick={startRound}>重新连接</button>
        </section>
      )}

      {(status === "quiz" || status === "submitting") && question && (
        <section className="quiz-area" aria-label="单词测验">
          <div className="progress-row">
            <span>进度</span>
            <strong>{position} <small>/ {round.total}</small></strong>
          </div>
          <div className="progress-track" aria-label={`已完成 ${progress}%`}>
            <span style={{ width: `${progress}%` }} />
          </div>

          <article className={`quiz-card ${feedback ? (feedback.isCorrect ? "is-correct" : "is-wrong") : ""}`}>
            <p className="prompt-label">这个词的中文意思是？</p>
            <div className="word-block">
              <h2 lang="ja">{question.term}</h2>
              {question.reading !== question.term.replace(/（[ⅠⅡⅢ]）/, "") && (
                <p lang="ja">{question.reading}</p>
              )}
            </div>

            <form onSubmit={submitAnswer}>
              <div className="answer-label-row">
                <label htmlFor="answer">输入中文意思</label>
                <button
                  className={`sound-button ${isSpeaking ? "is-speaking" : ""}`}
                  type="button"
                  onClick={playPronunciation}
                  aria-label={`播放 ${question.term} 的日语发音`}
                  aria-pressed={isSpeaking}
                  title="播放日语发音"
                >
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path d="M4 9.5v5h3.5l4.5 3.75V5.75L7.5 9.5H4Z" />
                    <path className="sound-wave" d="M15 9a4 4 0 0 1 0 6M17.5 6.5a7.5 7.5 0 0 1 0 11" />
                  </svg>
                </button>
              </div>
              <input
                ref={inputRef}
                id="answer"
                value={answer}
                onChange={(event) => setAnswer(event.target.value)}
                placeholder="例如：打开"
                autoComplete="off"
                disabled={Boolean(feedback) || status === "submitting"}
                aria-describedby={feedback ? "answer-feedback" : "answer-hint"}
              />
              {!feedback && <p id="answer-hint" className="input-hint">按 Enter 也可以确认</p>}
              <p
                className={speechHasError ? "speech-status" : "sr-only"}
                role="status"
                aria-live="polite"
              >
                {speechNotice}
              </p>

              {error && <p className="inline-error" role="alert">{error}</p>}

              {feedback && (
                <div
                  id="answer-feedback"
                  className={`feedback ${feedback.isCorrect ? "correct" : "wrong"}`}
                  role="status"
                  aria-live="polite"
                >
                  <Mark correct={feedback.isCorrect} />
                  <div>
                    <strong>{feedback.isCorrect ? "回答正确" : "回答错误"}</strong>
                    <p>参考答案：{feedback.correctAnswer}</p>
                  </div>
                </div>
              )}

              {!feedback ? (
                <button
                  className="primary-button"
                  type="submit"
                  disabled={!answer.trim() || status === "submitting"}
                >
                  {status === "submitting" ? "正在确认…" : "确认答案"}
                  <span aria-hidden="true">→</span>
                </button>
              ) : (
                <button className="primary-button" type="button" onClick={goNext} autoFocus>
                  {feedback.isComplete ? "查看成绩" : "下一题"}
                  <span aria-hidden="true">→</span>
                </button>
              )}
            </form>
          </article>

          <div className="live-score" aria-live="polite">
            <span>本轮答对</span>
            <strong>{correctCount}</strong>
          </div>
        </section>
      )}

      {status === "summary" && summary && (
        <div className="quiz-card"><Summary summary={summary} onRestart={startRound} /></div>
      )}

      <footer>ことばは、毎日すこしずつ。</footer>
    </main>
  );
}
