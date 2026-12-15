from typing import Protocol

from cachetools import TTLCache

from weather_api.weather.schemas import CityWeather


class WeatherCache(Protocol):
    """Async so a shared store (e.g. Redis) can replace the in-process one."""

    async def get(self, owm_id: int) -> CityWeather | None: ...

    async def set(self, owm_id: int, value: CityWeather) -> None: ...


class InMemoryWeatherCache:
    """Per-process TTL cache. Each worker keeps its own copy."""

    def __init__(self, *, ttl_seconds: int, max_size: int) -> None:
        self._entries: TTLCache[int, CityWeather] = TTLCache(maxsize=max_size, ttl=ttl_seconds)

    async def get(self, owm_id: int) -> CityWeather | None:
        return self._entries.get(owm_id)

    async def set(self, owm_id: int, value: CityWeather) -> None:
        self._entries[owm_id] = value
