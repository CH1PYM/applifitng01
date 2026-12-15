import asyncio
import logging

from weather_api.cities.errors import CityNotFound
from weather_api.cities.repository import CityRepository
from weather_api.cities.schemas import City, CityWithWeather
from weather_api.weather.errors import CityNotRecognised, WeatherProviderUnavailable
from weather_api.weather.schemas import Weather
from weather_api.weather.service import WeatherService

logger = logging.getLogger(__name__)


class CityService:
    def __init__(self, repository: CityRepository, weather: WeatherService) -> None:
        self._repository = repository
        self._weather = weather

    async def list_with_weather(self) -> list[CityWithWeather]:
        cities = self._repository.list()
        weathers = await asyncio.gather(*(self._weather_or_none(city) for city in cities))
        return [
            CityWithWeather(**city.model_dump(), weather=weather)
            for city, weather in zip(cities, weathers, strict=True)
        ]

    async def add(self, name: str) -> City:
        """Save a City, verifying it against the weather provider first."""
        resolved = await self._weather.by_name(name)
        return self._repository.add(resolved.city)

    def delete(self, city_id: int) -> None:
        if not self._repository.delete(city_id):
            raise CityNotFound(f"No saved city with id {city_id}.")

    async def _weather_or_none(self, city: City) -> Weather | None:
        # One failing City must not take down the whole list.
        try:
            return (await self._weather.by_owm_id(city.owm_id)).weather
        except (CityNotRecognised, WeatherProviderUnavailable) as exc:
            logger.warning("No weather for city %s (owm_id %s): %s", city.id, city.owm_id, exc.title)
            return None
