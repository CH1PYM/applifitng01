# 02 Forecast in the City detail (frontend)

Status: resolved

Clicking a City card opens a detail that loads `GET /api/forecast/{owm_id}` (contract in `../spec.md`) and shows one row per day: weekday label (first day "Today"), icon, description, min/max temperature, chance of precipitation.

## Acceptance

- The forecast loads only when the detail opens, not with the dashboard.
- Loading, error (problem+json `detail`) and empty states are shown.
- Detail is keyboard reachable and closable (Esc), with an accessible name; icons have alt text.
- Dates are rendered as given (already the City's local day); do not shift them by the browser's timezone.
- Tests cover success, error and the day labels; `pnpm lint` and `pnpm build` pass.

## Answer

`src/features/forecast/` (types, `fetchForecast`, `useForecast`, `ForecastDialog`). Each city card has a "5-day forecast" button that mounts a native modal `<dialog>` (Esc, focus trap, `aria-labelledby`), which only then loads the Forecast. Day labels come from `formatDayLabel`, which never shifts the date into the viewer's timezone. Tests in `ForecastDialog.test.tsx` and `lib/format.test.ts`.
