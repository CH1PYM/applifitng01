import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { city } from "../../../test/fixtures";
import { CityWeatherCard } from "./CityWeatherCard";

describe("CityWeatherCard", () => {
  it("shows the city's weather", () => {
    render(<CityWeatherCard city={city()} />);

    expect(screen.getByRole("article", { name: /Prague/ })).toBeInTheDocument();
    expect(screen.getByRole("img", { name: "broken clouds" })).toBeInTheDocument();
    expect(screen.getByText("8°C")).toBeInTheDocument();
    expect(screen.getByText("07:54")).toBeInTheDocument();
    expect(screen.getByText("1027 hPa")).toBeInTheDocument();
  });

  it("explains when weather is unavailable for one city", () => {
    render(<CityWeatherCard city={city({ weather: null })} />);

    expect(screen.getByText(/temporarily unavailable/)).toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });
});
