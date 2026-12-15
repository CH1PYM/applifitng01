// Mirrors the backend's response models (backend/src/weather_api/forecast/schemas.py).

/** One local day of a Forecast, in metric units. */
export type DailyForecast = {
  /** "YYYY-MM-DD", already the City's local calendar day. */
  date: string;
  temp_min: number;
  temp_max: number;
  description: string;
  icon: string;
  /** Highest chance of precipitation of the day, 0–1. */
  precipitation_probability: number;
};

export type CityForecast = {
  city: { owm_id: number; name: string; country: string; lat: number; lon: number };
  /** Up to 5 consecutive days starting today; today covers only its remaining hours. */
  days: DailyForecast[];
};
