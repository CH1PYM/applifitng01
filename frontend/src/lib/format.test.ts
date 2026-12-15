import { describe, expect, it } from "vitest";
import { formatLocalTime, formatTemperature, formatVisibility } from "./format";

describe("formatLocalTime", () => {
  it("keeps the city's own offset instead of converting to the viewer's timezone", () => {
    expect(formatLocalTime("2026-12-15T09:40:04-06:00")).toBe("09:40");
  });

  it("falls back to a dash for malformed input", () => {
    expect(formatLocalTime("nonsense")).toBe("–");
  });
});

describe("formatTemperature", () => {
  it("rounds instead of truncating", () => {
    expect(formatTemperature(8.6)).toBe("9°C");
    expect(formatTemperature(-3.79)).toBe("-4°C");
  });
});

describe("formatVisibility", () => {
  it("converts metres to kilometres and handles missing data", () => {
    expect(formatVisibility(10000)).toBe("10.0 km");
    expect(formatVisibility(null)).toBe("–");
  });
});
