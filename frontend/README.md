# Frontend

The weather dashboard, built with React, TypeScript, Vite and Tailwind. It talks only to the backend
(`/api`, proxied by Vite to http://localhost:8000); it never calls OpenWeather directly and holds no API keys.

## Running it

Needs Node 22 (`.nvmrc`) and the backend running.

```bash
pnpm install
pnpm dev
```

The app runs on http://localhost:5173. Set `API_PROXY_TARGET` to point the proxy at a backend on another port.

## Checks

```bash
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

## Layout

Organised by feature, like the backend: `src/api/` (fetch wrapper that turns problem+json errors into `ApiError`),
`src/features/cities/` (types mirroring the backend schemas, data hook, components), `src/features/forecast/`
(5-day forecast dialog opened from a city card), `src/lib/` (formatting helpers).
