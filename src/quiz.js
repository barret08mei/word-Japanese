export function calculateAccuracy(correct, total) {
  return total > 0 ? Math.round((correct / total) * 100) : 0;
}

export function getSpeakableText(question) {
  const text = question.reading || question.term.replace(/（[ⅠⅡⅢ]）/, "");
  return text.replace(/[～〜]/g, "").trim();
}

export async function requestJson(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error?.message || "请求失败，请稍后重试");
  }
  return payload;
}
