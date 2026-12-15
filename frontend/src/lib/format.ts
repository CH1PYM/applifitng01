/**
 * "HH:MM" from an ISO 8601 timestamp, in the timezone the timestamp was written in.
 * The backend sends sunrise/sunset with the City's own offset, so this is the City's
 * local time, not the viewer's.
 */
export function formatLocalTime(iso: string): string {
  const match = /T(\d{2}:\d{2})/.exec(iso);
  return match ? match[1] : "–";
}

export function formatTemperature(celsius: number): string {
  return `${Math.round(celsius)}°C`;
}

export function formatVisibility(meters: number | null): string {
  return meters === null ? "–" : `${(meters / 1000).toFixed(1)} km`;
}
