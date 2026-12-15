from typing import Protocol

from weather_api.weather.cache import WeatherCache
from weather_api.weather.schemas import CityWeather


class WeatherProvider(Protocol):
    async def by_name(self, name: str) -> CityWeather: ...

    async def by_owm_id(self, owm_id: int) -> CityWeather: ...


class WeatherService:
    """Looks up current Weather, caching successful lookups by the provider's city id.

    Errors are never cached, so a provider outage heals as soon as the provider does.
    """

    def __init__(self, provider: WeatherProvider, cache: WeatherCache) -> None:
        self._provider = provider
        self._cache = cache

    async def by_name(self, name: str) -> CityWeather:
        result = await self._provider.by_name(name)
        await self._cache.set(result.city.owm_id, result)
        return result

    async def by_owm_id(self, owm_id: int) -> CityWeather:
        if (cached := await self._cache.get(owm_id)) is not None:
            return cached
        result = await self._provider.by_owm_id(owm_id)
        await self._cache.set(owm_id, result)
        return result
