from typing import Protocol

from weather_api.core.cache import Cache
from weather_api.forecast.daily import ThreeHourlyForecast, summarise_by_local_day
from weather_api.forecast.schemas import CityForecast


class ForecastProvider(Protocol):
    async def by_owm_id(self, owm_id: int) -> ThreeHourlyForecast: ...


type ForecastCache = Cache[int, CityForecast]


class ForecastService:
    """Daily Forecast for a City, caching successful lookups by the provider's city id.

    Errors are never cached, so a provider outage heals as soon as the provider does.
    """

    def __init__(self, provider: ForecastProvider, cache: ForecastCache) -> None:
        self._provider = provider
        self._cache = cache

    async def by_owm_id(self, owm_id: int) -> CityForecast:
        if (cached := await self._cache.get(owm_id)) is not None:
            return cached
        raw = await self._provider.by_owm_id(owm_id)
        result = CityForecast(city=raw.city, days=summarise_by_local_day(raw.slots, raw.utc_offset))
        await self._cache.set(owm_id, result)
        return result
