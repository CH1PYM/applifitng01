# Forecast: 5-day daily Forecast in the City detail

Clicking a City card opens its detail, which shows the Forecast for the next 5 local days (see `GLOSSARY.md`).

## Decisions

- Data source: OpenWeather `/data/2.5/forecast` (5 day / 3 hour), the only free forecast. The daily `/forecast/daily` and One Call are paid.
- We derive the daily summary ourselves, grouped by the City's **local** calendar day (`city.timezone` offset):
  - `temp_min`/`temp_max` = extremes of the day's 3-hourly `temp` (the slots' own `temp_min`/`temp_max` are city-spread, not daily).
  - `description`/`icon` = the slot closest to local noon.
  - `precipitation_probability` = the day's highest `pop` (0–1).
- Up to 5 days starting today; today covers only its remaining hours. The trailing partial 6th day is dropped.
- City is identified by the provider's `owm_id` (every saved City has it), so the endpoint also works for unsaved cities.
- Cached per `owm_id` for 30 min (`FORECAST_CACHE_TTL_SECONDS`); errors are not cached. Metric only, like current Weather.

## API contract

`GET /api/forecast/{owm_id}` → `200`

```json
{
  "city": { "owm_id": 3067696, "name": "Prague", "country": "CZ", "lat": 50.088, "lon": 14.4208 },
  "days": [
    { "date": "2026-12-15", "temp_min": 7.89, "temp_max": 8.35, "description": "overcast clouds", "icon": "04d", "precipitation_probability": 0.2 }
  ]
}
```

Errors are RFC 9457 `application/problem+json`: `404 /problems/city-not-recognised`, `502 /problems/weather-provider-unavailable`, `422 /problems/validation-error` (non-positive or non-integer id).

## Issues

- `issues/01-forecast-backend.md`: done
- `issues/02-forecast-frontend.md`: done
