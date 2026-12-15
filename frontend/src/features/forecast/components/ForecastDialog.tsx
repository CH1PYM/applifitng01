import { CloudRainIcon, XIcon } from "lucide-react";
import { useEffect, useRef } from "react";
import { formatDayLabel, formatProbability, formatTemperature } from "../../../lib/format";
import type { DailyForecast } from "../types";
import { useForecast } from "../useForecast";

type ForecastDialogProps = {
  owmId: number;
  cityName: string;
  onClose: () => void;
};

/** Modal with a City's 5-day Forecast; it loads the Forecast when it opens. */
export function ForecastDialog({ owmId, cityName, onClose }: ForecastDialogProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const { state, reload } = useForecast(owmId);
  const headingId = `forecast-${owmId}-title`;

  useEffect(() => {
    const dialog = dialogRef.current;
    if (dialog && !dialog.open) dialog.showModal();
  }, []);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={headingId}
      onClose={onClose}
      className="m-auto w-full max-w-lg rounded-xl bg-white p-0 shadow-xl backdrop:bg-gray-900/50"
    >
      <header className="flex items-center justify-between bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-4">
        <h2 id={headingId} className="text-xl font-bold text-white">
          5-day forecast for {cityName}
        </h2>
        <button
          type="button"
          onClick={() => dialogRef.current?.close()}
          aria-label="Close forecast"
          className="rounded p-1 text-white hover:bg-blue-700 focus-visible:outline-2 focus-visible:outline-white"
        >
          <XIcon className="h-5 w-5" aria-hidden="true" />
        </button>
      </header>

      <div className="p-6">
        {state.status === "loading" && (
          <p role="status" className="text-gray-600">
            Loading forecast…
          </p>
        )}

        {state.status === "error" && (
          <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-800">
            <p>Could not load the forecast: {state.error.message}</p>
            <button
              type="button"
              onClick={reload}
              className="mt-2 rounded bg-red-600 px-3 py-1 font-medium text-white hover:bg-red-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600"
            >
              Try again
            </button>
          </div>
        )}

        {state.status === "success" &&
          (state.forecast.days.length === 0 ? (
            <p className="text-gray-600">No forecast available for {cityName}.</p>
          ) : (
            <ol className="divide-y divide-gray-100">
              {state.forecast.days.map((day, index) => (
                <ForecastRow key={day.date} day={day} isToday={index === 0} />
              ))}
            </ol>
          ))}
      </div>
    </dialog>
  );
}

function ForecastRow({ day, isToday }: { day: DailyForecast; isToday: boolean }) {
  return (
    <li className="grid grid-cols-[5rem_3rem_1fr_auto] items-center gap-3 py-2">
      <time dateTime={day.date} className="font-semibold text-gray-900">
        {formatDayLabel(day.date, isToday)}
      </time>
      <img
        src={`https://openweathermap.org/img/wn/${day.icon}@2x.png`}
        alt={day.description}
        className="h-12 w-12"
      />
      <div>
        <p className="capitalize text-gray-700">{day.description}</p>
        <p className="flex items-center gap-1 text-sm text-blue-700">
          <CloudRainIcon className="h-4 w-4" aria-hidden="true" />
          <span>
            <span className="sr-only">Chance of precipitation </span>
            {formatProbability(day.precipitation_probability)}
          </span>
        </p>
      </div>
      <p className="text-right whitespace-nowrap">
        <span className="sr-only">High </span>
        <span className="font-semibold text-gray-900">{formatTemperature(day.temp_max)}</span>
        <span aria-hidden="true"> / </span>
        <span className="sr-only">, low </span>
        <span className="text-gray-500">{formatTemperature(day.temp_min)}</span>
      </p>
    </li>
  );
}
