from datetime import datetime

from pydantic import BaseModel


class CityRef(BaseModel):
    """A City as the weather provider identifies it."""

    owm_id: int
    name: str
    country: str
    lat: float
    lon: float


class Weather(BaseModel):
    """Current conditions for a City, in metric units."""

    description: str
    icon: str
    temp: float
    feels_like: float
    temp_min: float
    temp_max: float
    pressure: int
    humidity: int
    wind_speed: float
    wind_deg: int | None
    visibility: int | None
    sunrise: datetime
    sunset: datetime


class CityWeather(BaseModel):
    city: CityRef
    weather: Weather
