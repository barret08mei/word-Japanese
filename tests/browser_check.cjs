const { chromium } = require("playwright");


(async () => {
  const screenshotPath = process.argv[2];
  const browser = await chromium.launch({
    headless: true,
    executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  });
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const consoleProblems = [];

  await page.addInitScript(() => {
    window.__spokenWords = [];
    class FakeUtterance {
      constructor(text) {
        this.text = text;
      }
    }
    Object.defineProperty(window, "SpeechSynthesisUtterance", { value: FakeUtterance });
    Object.defineProperty(window, "speechSynthesis", {
      value: {
        cancel() {},
        getVoices() { return [{ lang: "ja-JP", name: "Japanese" }]; },
        speak(utterance) {
          window.__spokenWords.push(utterance.text);
          utterance.onstart?.();
          setTimeout(() => utterance.onend?.(), 10);
        },
      },
    });
  });

  page.on("console", (message) => {
    if (["error", "warning"].includes(message.type())) consoleProblems.push(message.text());
  });
  page.on("pageerror", (error) => consoleProblems.push(error.message));

  await page.goto("http://127.0.0.1:8000", { waitUntil: "networkidle" });
  const responsive = [];
  for (const width of [320, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    responsive.push({
      width,
      hasHorizontalOverflow: await page.evaluate(
        () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
      ),
    });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: /播放 .* 的日语发音/ }).click();
  const spokenWords = await page.evaluate(() => window.__spokenWords);
  if (!spokenWords[0] || /[ⅠⅡⅢ～〜]/.test(spokenWords[0])) {
    throw new Error(`Unexpected spoken text: ${spokenWords[0]}`);
  }
  await page.getByLabel("输入中文意思").fill("这是一个错误答案");
  await page.getByRole("button", { name: "确认答案" }).click();
  await page.getByText("回答错误", { exact: true }).waitFor();

  await page.getByRole("button", { name: "下一题" }).click();
  await page.route("**/api/answers", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        isCorrect: true,
        correctAnswer: "正确答案",
        correctCount: 1,
        answeredCount: 2,
        isComplete: false,
        nextPosition: 3,
        nextQuestion: { id: "next", term: "次", reading: "つぎ" },
      }),
    });
  });
  await page.getByLabel("输入中文意思").fill("正确答案");
  await page.getByRole("button", { name: "确认答案" }).click();
  await page.getByText("回答正确", { exact: true }).waitFor();
  await page.screenshot({ path: screenshotPath, fullPage: true });

  const result = {
    title: await page.title(),
    feedback: await page.getByText("回答正确", { exact: true }).textContent(),
    nextButton: await page.getByRole("button", { name: "下一题" }).isVisible(),
    spokenWords,
    responsive,
    consoleProblems,
  };
  console.log(JSON.stringify(result, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
