import { describe, expect, it } from "vitest";

import { calculateAccuracy, getSpeakableText } from "./quiz";


describe("calculateAccuracy", () => {
  it("returns a rounded percentage", () => {
    expect(calculateAccuracy(2, 3)).toBe(67);
  });

  it("returns zero before a round starts", () => {
    expect(calculateAccuracy(0, 0)).toBe(0);
  });
});

describe("getSpeakableText", () => {
  it("uses the kana reading instead of verb group markers", () => {
    expect(getSpeakableText({ term: "開けます（Ⅱ）", reading: "あけます" })).toBe("あけます");
  });

  it("removes placeholder marks before speaking", () => {
    expect(getSpeakableText({ term: "～方", reading: "～かた" })).toBe("かた");
  });
});
