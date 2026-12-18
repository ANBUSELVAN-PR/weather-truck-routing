import { describe, expect, it } from "vitest";
import { formatDuration } from "./format";

describe("formatDuration", () => {
  it("formats hours and minutes", () => {
    expect(formatDuration(125)).toBe("2h 5m");
  });

  it("formats sub-hour durations", () => {
    expect(formatDuration(45)).toBe("45m");
  });
});
