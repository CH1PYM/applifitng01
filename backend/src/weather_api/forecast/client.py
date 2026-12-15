from datetime import UTC, datetime, timedelta

import httpx2 as httpx
from pydantic import BaseModel

from weather_api.forecast.daily import ForecastSlot, ThreeHourlyForecast
from weather_api.weather.client import fetch_from_openweather
from weather_api.weather.schemas import CityRef


class _Coord(BaseModel):
    lat: float
    lon: float


class _City(BaseModel):
    id: int
    name: str
    coord: _Coord
    country: str
    timezone: int


class _Condition(BaseModel):
    description: str
    icon: str


class _Main(BaseModel):
    temp: float


class _Slot(BaseModel):
    dt: int
    main: _Main
    weather: list[_Condition]
    pop: float = 0.0


class _ForecastPayload(BaseModel):
    """The subset of OpenWeather's /data/2.5/forecast (5 day / 3 hour) response we rely on."""

    city: _City
    list: list[_Slot]


def parse_forecast(raw: object) -> ThreeHourlyForecast:
    payload = _ForecastPayload.model_validate(raw)
    return ThreeHourlyForecast(
        city=CityRef(
            owm_id=payload.city.id,
            name=payload.city.name,
            country=payload.city.country,
            lat=payload.city.coord.lat,
            lon=payload.city.coord.lon,
        ),
        utc_offset=timedelta(seconds=payload.city.timezone),
        slots=[
            ForecastSlot(
                at=datetime.fromtimestamp(slot.dt, UTC),
                temp=slot.main.temp,
                description=slot.weather[0].description,
                icon=slot.weather[0].icon,
                precipitation_probability=slot.pop,
            )
            for slot in payload.list
        ],
    )


class OpenWeatherForecastClient:
    """Fetches the 5 day / 3 hour Forecast from OpenWeather, always in metric units."""

    def __init__(self, http: httpx.AsyncClient, url: str, api_key: str) -> None:
        self._http = http
        self._url = url
        self._api_key = api_key

    async def by_owm_id(self, owm_id: int) -> ThreeHourlyForecast:
        return await fetch_from_openweather(
            self._http,
            self._url,
            {"id": owm_id, "appid": self._api_key, "units": "metric"},
            describe=f"id {owm_id}",
            parse=parse_forecast,
        )
