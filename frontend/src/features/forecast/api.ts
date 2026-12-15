import { apiGet } from "../../api/client";
import type { CityForecast } from "./types";

export function fetchForecast(owmId: number, signal?: AbortSignal): Promise<CityForecast> {
  return apiGet<CityForecast>(`/forecast/${owmId}`, signal);
}
