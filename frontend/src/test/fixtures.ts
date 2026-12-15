import type { CityWithWeather, Weather } from "../features/cities/types";

export const weather: Weather = {
  description: "broken clouds",
  icon: "04d",
  temp: 8.41,
  feels_like: 4.68,
  temp_min: 7.4,
  temp_max: 9.18,
  pressure: 1027,
  humidity: 90,
  wind_speed: 7.72,
  wind_deg: 230,
  visibility: 10000,
  sunrise: "2026-12-15T07:54:35+01:00",
  sunset: "2026-12-15T16:00:15+01:00",
};

export function city(overrides: Partial<CityWithWeather> = {}): CityWithWeather {
  return {
    id: 1,
    owm_id: 3067696,
    name: "Prague",
    country: "CZ",
    lat: 50.088,
    lon: 14.4208,
    created_at: "2026-12-15T14:00:00Z",
    weather,
    ...overrides,
  };
}
