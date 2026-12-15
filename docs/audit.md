# Codebase audit (initial commit `bc97482`)

Light audit against the goals in `README.md`: structure, separation of concerns, typing and validation, error handling, security, accessibility, testing, scale. Line references point at the initial commit.

## Verified baseline

| Check | Result |
| --- | --- |
| Backend `uv run pytest` (1st run) | 7 passed — but against the live OpenWeather API |
| Backend `uv run pytest` (2nd run) | **1 failed** (`test_cities: assert 5 == 4`) — state leaks via `weather.db` |
| Frontend `pnpm lint` | 0 errors, 1 warning (`react-hooks/exhaustive-deps` in `WeatherCard.tsx:60`) |
| Frontend `pnpm exec tsc -b` / `pnpm build` | pass |
| Backend lint / type check, frontend tests, CI | none exist |

## P0 — Security (fix first)

1. **Committed secrets.** OpenWeather API key in `backend/src/weather_api/constants.py:1` and `frontend/src/constants.ts:1`; admin token `admin123` in `constants.py:3`. The key is in git history → must be **rotated**, not just moved. Move config to env (`pydantic-settings` + `.env.example`), never ship the key to the browser.
2. **SQL injection on every query** built via string concatenation / `%`: `main.py:25, 99, 107, 110, 119, 128`. Use parameterised queries (or an ORM / query layer).
3. **`/health` leaks the API key** — returns the full upstream URL incl. `appid` (`main.py:91-93`); `print` also logs it (`main.py:46`). Health should not call upstream on every hit.
4. **Auth:** admin token in a query string (ends up in logs), compared non-constant-time, failure returns HTTP 200 `{"error": ...}` (`main.py:124-127`). Use a header (`Authorization`/`X-API-Key`) via a FastAPI dependency, return 401/403.
5. **`debug=True`** in prod (`main.py:10`); **CORS `*` with `allow_credentials=True`** (`main.py:12-18`) — restrict to configured origins.
6. Upstream over plain **`http://`** (`constants.py:2`).
7. Dockerfile runs as root with `--reload` in the production `CMD`.

## P1 — Correctness bugs

- **Cache ignores `units`**: key is just `city` (`main.py:42, 85`) → after a metric request, imperial returns metric values (and vice versa). Cache is unbounded, has no TTL, and caches errors.
- **Wrong conversion**: Kelvin − 273 instead of 273.15, then `int()` truncates (`main.py:56-74`). Simpler: ask OpenWeather for `units=metric|imperial`. `kelvin_to_celsius` is unused; commented-out dead code at `main.py:35-38`.
- **No input validation**: `city: str = None` → stores/queries literal `"None"`; `units` accepts anything (should be `Literal["metric","imperial"]`); `POST /cities` reads raw JSON → missing `name` = 500; `delete_city(id)` untyped.
- **Errors returned as HTTP 200** (`main.py:50-54`, unknown city); upstream failures swallowed by bare `except Exception`; missing optional fields (`visibility`, `wind.deg`) → `KeyError` 500.
- **Sunrise/sunset** formatted in the server's timezone, not the city's (`main.py:80-81`); same in the frontend (`WeatherCard.tsx:62-67`, browser timezone). OpenWeather returns `timezone` offset.
- **Blocking I/O in async handlers**: sync `requests.get` (no timeout) and sync `sqlite3` inside `async def` block the event loop. Use `httpx.AsyncClient` with timeout, or plain `def` handlers.
- **N+1 in `GET /cities`** (`main.py:107-111`): per-city COUNT query + sequential upstream call.
- Deleting a nonexistent city returns `ok`; duplicate cities allowed.
- Inconsistent response casing: `feelsLike`, `windSpeed` vs `temp_min`, `wind_deg`.

## P1 — Backend structure (scale)

Everything lives in one `main.py` with import-time side effects (DB connect, schema creation, seeding at `main.py:20-26`), a global shared `sqlite3` connection across threads, a module-level dict cache and `from constants import *`. Suggested layout:

```
weather_api/
  main.py            # create_app() factory, lifespan, router registration
  config.py          # Settings (pydantic-settings, env)
  api/               # routers per resource: weather.py, cities.py, health.py
  schemas.py         # Pydantic request/response models (response_model=…)
  services/          # business logic (weather service, cities service)
  clients/openweather.py  # typed async upstream client, timeout, error mapping
  db/                # session/connection via Depends, repositories, migrations (Alembic)
  errors.py          # domain exceptions → HTTP exception handlers
```

Plus: `logging` instead of `print`, DB path from config (not CWD), `weather.db` in `.gitignore`, versioned API prefix (`/api/v1`) which also lines up with the Vite `/api` proxy.

## P1 — Frontend

- **Bypasses the backend** and calls OpenWeather with the exposed key (`WeatherCard.tsx:53-55`). The Vite proxy for `/api` exists (`vite.config.ts:8`) but is unused, and the backend has no `/api` prefix (proxy needs `rewrite` or backend prefix).
- **Hardcoded city list** in `App.tsx:7-10` duplicates the backend seed — should come from `GET /cities`.
- **Data fetching**: no `res.ok` check, no error state, no loading state (`return null`), no abort on unmount, missing `city` dependency (the lint warning), `console.log` (`WeatherCard.tsx:69`). Extract an API client + hook (or TanStack Query); validate responses (e.g. zod) instead of trusting a hand-written type of the raw upstream payload.
- **Units**: `°C` hardcoded although the backend supports imperial.
- **Component structure**: one 190-line component; extract repeated stat tile, temperature panel, sun times; `formatTime` → `lib/`.
- **Accessibility**: `<img>` without `alt` (`WeatherCard.tsx:83`); div soup — use `<main>`, `<article>`, headings (`<h2>` city name), `<dl>` for stats; decorative icons `aria-hidden`; no page `<h1>`.
- **Boilerplate leftovers**: `<title>vite</title>` and missing `/vite.svg` favicon (`index.html:5,7`), package name `"vite"`; mixed quote styles (no Prettier).

## P2 — Testing & tooling

- Backend tests are integration tests against the **live upstream** and a **shared on-disk DB**, order-dependent (delete id 1 then expect 4 rows) and non-idempotent. Assert 200 on error paths. Fix: app factory + `dependency_overrides` for DB (in-memory / tmp path) and upstream client (fake or `respx`), fixtures per test, unit tests for conversion/mapping, tests for validation and auth failures.
- Frontend has no tests → add Vitest + Testing Library (+ MSW for API mocks).
- Add `ruff` (lint + format) and `mypy`/`pyright` to backend `dev` group; Prettier and type-aware `typescript-eslint` config for frontend.
- No CI → GitHub Actions running backend lint/typecheck/tests and frontend lint/build/tests on PRs.
- Optional: `.nvmrc` (Node 22), root task runner (`Makefile`/`justfile`), pre-commit hooks, `docker-compose` at root for both services.

## Suggested order for the 45-minute session

1. Secrets → env config + `.env.example`; parameterised SQL; fix `/health` leak; header auth with 401; tighten CORS/debug. *(P0, mostly mechanical, high signal.)*
2. Pydantic schemas + validation, proper HTTP errors, cache key incl. units, use upstream `units`. Split `main.py` into routers / service / client / repository with `Depends`.
3. Make tests hermetic (DB + upstream overrides); add ruff.
4. Frontend: API client calling backend via `/api`, cities from `GET /cities`, loading/error states, a11y fixes, split components.
5. Open PR, merge, then the feature (e.g. add/remove city UI on top of existing `POST/DELETE /cities`, or a unit toggle / search).
