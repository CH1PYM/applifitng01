import {
  CalendarDaysIcon,
  DropletsIcon,
  EyeIcon,
  GaugeIcon,
  SunriseIcon,
  SunsetIcon,
  ThermometerIcon,
  WindIcon,
} from "lucide-react";
import { useState } from "react";
import { formatLocalTime, formatTemperature, formatVisibility } from "../../../lib/format";
import { ForecastDialog } from "../../forecast/components/ForecastDialog";
import type { CityWithWeather, Weather } from "../types";
import { StatTile } from "./StatTile";

export function CityWeatherCard({ city }: { city: CityWithWeather }) {
  const headingId = `city-${city.id}-name`;
  const { weather } = city;
  const [forecastOpen, setForecastOpen] = useState(false);

  return (
    <article
      aria-labelledby={headingId}
      className="mx-auto w-full max-w-md overflow-hidden rounded-xl bg-white shadow-lg"
    >
      <header className="flex items-center justify-between bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-4">
        <div>
          <h2 id={headingId} className="text-2xl font-bold text-white">
            {city.name} <span className="text-base font-medium text-blue-100">{city.country}</span>
          </h2>
          {weather && <p className="capitalize text-blue-100">{weather.description}</p>}
        </div>
        {weather && (
          <img
            src={`https://openweathermap.org/img/wn/${weather.icon}@2x.png`}
            alt={weather.description}
            className="h-16 w-16"
          />
        )}
      </header>

      {weather ? (
        <WeatherDetails weather={weather} />
      ) : (
        <p className="p-6 text-gray-600">Weather for {city.name} is temporarily unavailable.</p>
      )}

      <footer className="px-6 pb-6">
        <button
          type="button"
          onClick={() => setForecastOpen(true)}
          aria-haspopup="dialog"
          aria-label={`5-day forecast for ${city.name}`}
          className="flex w-full items-center justify-center gap-2 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2 font-medium text-blue-800 hover:bg-blue-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600"
        >
          <CalendarDaysIcon className="h-4 w-4" aria-hidden="true" />
          5-day forecast
        </button>
      </footer>

      {forecastOpen && (
        <ForecastDialog owmId={city.owm_id} cityName={city.name} onClose={() => setForecastOpen(false)} />
      )}
    </article>
  );
}

function WeatherDetails({ weather }: { weather: Weather }) {
  return (
    <div className="space-y-4 p-6">
      <section
        aria-label="Temperature"
        className="rounded-lg border border-orange-100 bg-gradient-to-r from-orange-50 to-red-50 p-4"
      >
        <h3 className="mb-3 flex items-center gap-2 text-lg font-semibold text-orange-800">
          <ThermometerIcon className="h-5 w-5" aria-hidden="true" />
          Temperature
        </h3>
        <dl className="grid grid-cols-2 gap-3">
          <div>
            <dt className="text-sm text-orange-700">Current</dt>
            <dd className="text-2xl font-bold text-orange-900">{formatTemperature(weather.temp)}</dd>
          </div>
          <div>
            <dt className="text-sm text-orange-700">Feels like</dt>
            <dd className="text-lg font-semibold text-orange-800">
              {formatTemperature(weather.feels_like)}
            </dd>
            <dd className="text-sm text-orange-600">
              {formatTemperature(weather.temp_min)} – {formatTemperature(weather.temp_max)}
            </dd>
          </div>
        </dl>
      </section>

      <dl className="grid grid-cols-2 gap-4">
        <StatTile icon={GaugeIcon} label="Pressure" value={`${weather.pressure} hPa`} />
        <StatTile icon={DropletsIcon} label="Humidity" value={`${weather.humidity}%`} />
        <StatTile
          icon={WindIcon}
          label="Wind"
          value={`${weather.wind_speed} m/s`}
          hint={weather.wind_deg === null ? undefined : `${weather.wind_deg}°`}
        />
        <StatTile icon={EyeIcon} label="Visibility" value={formatVisibility(weather.visibility)} />
      </dl>

      <dl className="grid grid-cols-2 gap-4 rounded-lg border border-yellow-100 bg-gradient-to-r from-yellow-50 to-orange-50 p-4">
        <div>
          <dt className="flex items-center gap-2 text-sm font-medium text-yellow-800">
            <SunriseIcon className="w-4 min-w-4" aria-hidden="true" />
            Sunrise
          </dt>
          <dd className="text-lg font-semibold text-yellow-900">
            <time dateTime={weather.sunrise}>{formatLocalTime(weather.sunrise)}</time>
          </dd>
        </div>
        <div>
          <dt className="flex items-center gap-2 text-sm font-medium text-orange-800">
            <SunsetIcon className="w-4 min-w-4" aria-hidden="true" />
            Sunset
          </dt>
          <dd className="text-lg font-semibold text-orange-900">
            <time dateTime={weather.sunset}>{formatLocalTime(weather.sunset)}</time>
          </dd>
        </div>
      </dl>
    </div>
  );
}
