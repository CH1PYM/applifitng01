// Mirrors the backend's response models (backend/src/weather_api/*/schemas.py).

/** Current conditions for a City, in metric units. */
export type Weather = {
  description: string;
  icon: string;
  temp: number;
  feels_like: number;
  temp_min: number;
  temp_max: number;
  pressure: number;
  humidity: number;
  wind_speed: number;
  wind_deg: number | null;
  visibility: number | null;
  /** ISO 8601 in the City's own timezone, e.g. "2026-12-15T07:54:35+01:00". */
  sunrise: string;
  sunset: string;
};

export type City = {
  id: number;
  owm_id: number;
  name: string;
  country: string;
  lat: number;
  lon: number;
  created_at: string;
};

export type CityWithWeather = City & {
  /** Null when the weather provider could not answer for this City. */
  weather: Weather | null;
};
