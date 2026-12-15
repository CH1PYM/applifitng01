import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { CityWeatherCard } from "../../cities/components/CityWeatherCard";
import { city } from "../../../test/fixtures";
import type { CityForecast } from "../types";

const forecast: CityForecast = {
  city: { owm_id: 3067696, name: "Prague", country: "CZ", lat: 50.088, lon: 14.4208 },
  days: [
    { date: "2026-12-15", temp_min: 7.89, temp_max: 8.35, description: "overcast clouds", icon: "04d", precipitation_probability: 0.2 },
    { date: "2026-12-16", temp_min: 2.63, temp_max: 7.74, description: "few clouds", icon: "02d", precipitation_probability: 0 },
  ],
};

function jsonResponse(body: unknown, status = 200, contentType = "application/json") {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": contentType } });
}

async function openForecast() {
  render(<CityWeatherCard city={city()} />);
  await userEvent.click(screen.getByRole("button", { name: "5-day forecast for Prague" }));
  return screen.getByRole("dialog", { name: "5-day forecast for Prague" });
}

describe("Forecast dialog", () => {
  it("loads the forecast only when opened and lists one row per day", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(jsonResponse(forecast));
    render(<CityWeatherCard city={city()} />);
    expect(fetchMock).not.toHaveBeenCalled();

    await userEvent.click(screen.getByRole("button", { name: "5-day forecast for Prague" }));
    const dialog = screen.getByRole("dialog", { name: "5-day forecast for Prague" });

    const rows = await within(dialog).findAllByRole("listitem");
    expect(fetchMock).toHaveBeenCalledWith("/api/forecast/3067696", expect.anything());
    expect(rows).toHaveLength(2);
    expect(rows[0]).toHaveTextContent("Today");
    expect(rows[0]).toHaveTextContent("8°C");
    expect(rows[0]).toHaveTextContent("20%");
    expect(rows[1]).toHaveTextContent("Wed 16");
    expect(within(rows[1]).getByRole("img", { name: "few clouds" })).toBeInTheDocument();
  });

  it("shows the problem detail and can retry", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        jsonResponse(
          { type: "/problems/weather-provider-unavailable", title: "Weather provider unavailable", status: 502, detail: "Could not reach the weather provider." },
          502,
          "application/problem+json",
        ),
      )
      .mockResolvedValueOnce(jsonResponse(forecast));
    const dialog = await openForecast();

    expect(await within(dialog).findByRole("alert")).toHaveTextContent("Could not reach the weather provider.");
    await userEvent.click(within(dialog).getByRole("button", { name: "Try again" }));
    expect(await within(dialog).findAllByRole("listitem")).toHaveLength(2);
  });

  it("closes with the close button", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(jsonResponse(forecast));
    const dialog = await openForecast();

    await userEvent.click(within(dialog).getByRole("button", { name: "Close forecast" }));

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
});
