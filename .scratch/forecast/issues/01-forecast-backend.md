# 01 Forecast backend endpoint

Status: resolved

Add `GET /api/forecast/{owm_id}` per `../spec.md`.

## Answer

Implemented as the `backend/src/weather_api/forecast/` feature slice (client → `summarise_by_local_day` → cached service → router). The shared OpenWeather request/error mapping moved to `weather.client.fetch_from_openweather` and the TTL cache was generalised to `core/cache.py`. Tests: `tests/test_forecast_{daily,client,api}.py` against a recorded payload in `tests/fixtures/openweather_forecast_prague.json`. Verified live against OpenWeather.
