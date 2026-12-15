# Backend

The weather API, built with FastAPI and SQLite.

## Running it

Copy `.env.example` to `.env` and fill in `OPENWEATHER_API_KEY` and `ADMIN_TOKEN`. The app refuses to start without them.

With [uv](https://docs.astral.sh/uv/), which installs Python 3.12 for you:

```bash
uv sync
uv run uvicorn --factory weather_api.main:create_app --reload
```

Or with Docker:

```bash
docker compose up --build
```

The API runs on http://localhost:8000 and its interactive docs on http://localhost:8000/docs.

## Checks

```bash
uv run pytest       # no network: OpenWeather is faked
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

## Endpoints

| Endpoint                         | What it does                                                          |
| -------------------------------- | --------------------------------------------------------------------- |
| `GET /api/weather?city=Prague,CZ` | Current weather for any city, saved or not                           |
| `GET /api/forecast/{owm_id}`     | 5-day daily Forecast for a city by the provider's city id            |
| `GET /api/cities`                | Saved cities with current weather (`weather: null` if it can't load) |
| `POST /api/cities` 🔒            | Save a city; it is verified against OpenWeather first                 |
| `DELETE /api/cities/{id}` 🔒     | Remove a saved city                                                   |
| `GET /health`                    | Liveness; does not call OpenWeather                                   |

🔒 needs `Authorization: Bearer <ADMIN_TOKEN>`. All values are metric. Errors are
[RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) `application/problem+json`, with a specific `type`
such as `/problems/city-not-recognised` (404), `/problems/city-already-saved` (409) or
`/problems/weather-provider-unavailable` (502).

## Layout

Code is organised by feature (see `docs/adr/0001`): `weather/` (OpenWeather client, cache, service, router),
`forecast/` (5 day / 3 hour client, per-day summary, service, router), `cities/` (repository, service, router),
and `core/` for config, DB, auth, caching and error handling.
