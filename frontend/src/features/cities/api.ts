import { apiGet } from "../../api/client";
import type { CityWithWeather } from "./types";

export function fetchCities(signal?: AbortSignal): Promise<CityWithWeather[]> {
  return apiGet<CityWithWeather[]>("/cities", signal);
}
