import { describe, expect, it } from "vitest";
import { RISK_LABELS, riskColor } from "./riskColors";

describe("risk helpers", () => {
  it("uses text labels alongside colors", () => {
    expect(RISK_LABELS).toEqual(["Low", "Moderate", "High", "Severe", "No Travel"]);
  });

  it("returns a distinct no-travel color", () => {
    expect(riskColor(4)).toBe("#5b2d82");
  });
});
