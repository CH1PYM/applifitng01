import logging
from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone

import httpx2 as httpx
from pydantic import BaseModel, ValidationError

from weather_api.weather.errors import CityNotRecognised, WeatherProviderUnavailable
from weather_api.weather.schemas import CityRef, CityWeather, Weather

logger = logging.getLogger(__name__)

# httpx2 logs every request URL at INFO, and OpenWeather only accepts the API key as a
# query parameter, so those lines would leak the key once INFO logging is enabled.
logging.getLogger("httpx2").setLevel(logging.WARNING)


class _Coord(BaseModel):
    lat: float
    lon: float


class _Condition(BaseModel):
    description: str
    icon: str


class _Main(BaseModel):
    temp: float
    feels_like: float
    temp_min: float
    temp_max: float
    pressure: int
    humidity: int


class _Wind(BaseModel):
    speed: float
    deg: int | None = None


class _Sys(BaseModel):
    country: str
    sunrise: int
    sunset: int


class _CurrentWeatherPayload(BaseModel):
    """The subset of OpenWeather's /data/2.5/weather response we rely on."""

    id: int
    name: str
    coord: _Coord
    weather: list[_Condition]
    main: _Main
    wind: _Wind
    sys: _Sys
    visibility: int | None = None
    timezone: int


def parse_current_weather(raw: object) -> CityWeather:
    payload = _CurrentWeatherPayload.model_validate(raw)
    city_tz = timezone(timedelta(seconds=payload.timezone))

    def local_time(ts: int) -> datetime:
        return datetime.fromtimestamp(ts, UTC).astimezone(city_tz)

    condition = payload.weather[0]
    return CityWeather(
        city=CityRef(
            owm_id=payload.id,
            name=payload.name,
            country=payload.sys.country,
            lat=payload.coord.lat,
            lon=payload.coord.lon,
        ),
        weather=Weather(
            description=condition.description,
            icon=condition.icon,
            temp=payload.main.temp,
            feels_like=payload.main.feels_like,
            temp_min=payload.main.temp_min,
            temp_max=payload.main.temp_max,
            pressure=payload.main.pressure,
            humidity=payload.main.humidity,
            wind_speed=payload.wind.speed,
            wind_deg=payload.wind.deg,
            visibility=payload.visibility,
            sunrise=local_time(payload.sys.sunrise),
            sunset=local_time(payload.sys.sunset),
        ),
    )


class OpenWeatherClient:
    """Fetches current Weather from OpenWeather, always in metric units."""

    def __init__(self, http: httpx.AsyncClient, url: str, api_key: str) -> None:
        self._http = http
        self._url = url
        self._api_key = api_key

    async def by_name(self, name: str) -> CityWeather:
        return await self._fetch({"q": name}, describe=f"'{name}'")

    async def by_owm_id(self, owm_id: int) -> CityWeather:
        return await self._fetch({"id": owm_id}, describe=f"id {owm_id}")

    async def _fetch(self, query: dict[str, str | int], *, describe: str) -> CityWeather:
        return await fetch_from_openweather(
            self._http,
            self._url,
            {**query, "appid": self._api_key, "units": "metric"},
            describe=describe,
            parse=parse_current_weather,
        )


async def fetch_from_openweather[T](
    http: httpx.AsyncClient,
    url: str,
    params: dict[str, str | int],
    *,
    describe: str,
    parse: Callable[[object], T],
) -> T:
    """GET an OpenWeather endpoint and map its failures onto our domain errors.

    `describe` names the City in error messages and logs; `params` carries the API key.
    """
    try:
        response = await http.get(url, params=params)
    except httpx.HTTPError as exc:
        # Never log the exception message: it contains the URL with the API key.
        logger.warning("OpenWeather request for %s failed: %s", describe, type(exc).__name__)
        raise WeatherProviderUnavailable("Could not reach the weather provider.") from None

    if response.status_code == 404:
        raise CityNotRecognised(f"The weather provider does not recognise {describe}.")
    if response.is_error:
        logger.error("OpenWeather returned HTTP %s for %s", response.status_code, describe)
        raise WeatherProviderUnavailable("The weather provider returned an error.")

    try:
        return parse(response.json())
    except (ValueError, ValidationError):
        logger.exception("OpenWeather returned an unexpected payload for %s", describe)
        raise WeatherProviderUnavailable("The weather provider returned an unexpected response.") from None
