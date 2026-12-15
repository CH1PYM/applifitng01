from typing import Annotated

from fastapi import APIRouter, Query

from weather_api.weather.dependencies import WeatherServiceDep
from weather_api.weather.schemas import CityWeather

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("", response_model=CityWeather)
async def get_weather(
    city: Annotated[str, Query(min_length=1, max_length=100, pattern=r"\S", examples=["Prague,CZ"])],
    weather: WeatherServiceDep,
) -> CityWeather:
    """Current weather for a city by name, whether or not it is saved."""
    return await weather.by_name(city.strip())
