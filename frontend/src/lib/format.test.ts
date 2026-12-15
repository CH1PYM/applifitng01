import { describe, expect, it } from "vitest";
import {
  formatDayLabel,
  formatLocalTime,
  formatProbability,
  formatTemperature,
  formatVisibility,
} from "./format";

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

describe("formatDayLabel", () => {
  it("names the first day Today", () => {
    expect(formatDayLabel("2026-12-15", true)).toBe("Today");
  });

  it("shows weekday and day of month without shifting into the viewer's timezone", () => {
    expect(formatDayLabel("2026-12-16", false)).toBe("Wed 16");
    expect(formatDayLabel("2026-12-20", false)).toBe("Sun 20");
  });
});

describe("formatProbability", () => {
  it("turns 0–1 into a whole percentage", () => {
    expect(formatProbability(0.2)).toBe("20%");
    expect(formatProbability(0.856)).toBe("86%");
  });
});
