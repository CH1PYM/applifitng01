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

/**
 * "Today" or a short weekday with the day of month, e.g. "Wed 16", for a "YYYY-MM-DD" date.
 * The date is already the City's local day, so it is formatted as-is, never shifted into the
 * viewer's timezone.
 */
export function formatDayLabel(isoDate: string, isToday: boolean): string {
  if (isToday) return "Today";
  return new Date(`${isoDate}T00:00:00Z`).toLocaleDateString("en-GB", {
    weekday: "short",
    day: "numeric",
    timeZone: "UTC",
  });
}

export function formatProbability(probability: number): string {
  return `${Math.round(probability * 100)}%`;
}
