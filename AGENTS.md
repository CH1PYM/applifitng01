# AGENTS.md

## What this repo is

A small **weather dashboard** used as the Applifting fullstack live-coding exercise (see `README.md`). The task: refactor the codebase toward production quality, merge that via PR into `main`, then add one small feature (search, favorites, forecast…). Quality over quantity; design as if 100× more endpoints/components and a large team will maintain it.

| Folder      | Role                                                         | Stack                                    |
| ----------- | ------------------------------------------------------------ | ---------------------------------------- |
| `backend/`  | Weather API: proxies OpenWeather (current weather, 5-day forecast), stores saved cities in SQLite | Python 3.12, FastAPI, uv, pytest |
| `frontend/` | Dashboard of weather cards per city                          | React 19, TypeScript, Vite 7, Tailwind 4, pnpm |

Before refactoring, read the audit: `docs/audit.md` (known problems, ranked refactor plan).

## Commands

All commands run from inside the subproject folder. Each one below was verified to work.

### Backend (`cd backend`)

| Task | Command |
| --- | --- |
| Install deps | `uv sync` |
| Run API (http://localhost:8000, docs at `/docs`) | `uv run uvicorn --factory weather_api.main:create_app --reload` |
| Tests (no network, OpenWeather is faked) | `uv run pytest` |
| Lint / format | `uv run ruff check .` / `uv run ruff format --check .` |
| Type check (strict) | `uv run mypy` |
| Docker | `docker compose up --build` |

The app needs `backend/.env` (copy `.env.example`; `OPENWEATHER_API_KEY` and `ADMIN_TOKEN` are required) and refuses to start without it. Tests build their own settings and need no `.env`.

New tests fake OpenWeather through the fakes and recorded payloads in `tests/conftest.py` and `tests/fixtures/`; record a new fixture from the real API rather than hand-writing one.

### Frontend (`cd frontend`)

| Task | Command |
| --- | --- |
| Install deps | `pnpm install --frozen-lockfile` |
| Dev server (http://localhost:5173, proxies `/api` → `API_PROXY_TARGET`, default `:8000`) | `pnpm dev` |
| Tests (Vitest + Testing Library, jsdom) | `pnpm test` |
| Lint (ESLint) | `pnpm lint` |
| Type check | `pnpm typecheck` |
| Production build | `pnpm build` |

Requires **Node 22** (`.nvmrc`) with pnpm 9 (pinned via `packageManager`, served by corepack). If `pnpm` crashes with `ERR_VM_DYNAMIC_IMPORT_CALLBACK_MISSING`, the active Node is too old: `nvm use 22`.

Tests mock `fetch` per test; `src/test/setup.ts` shims the modal `<dialog>` API that jsdom lacks.

### Done = green

Before declaring a change done, run for every subproject you touched: backend `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy`; frontend `pnpm test`, `pnpm lint` and `pnpm build`. Report the result.

## Agent skills

See `CLAUDE.md` for issue tracker, triage labels and domain-docs conventions.
