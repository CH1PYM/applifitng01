from weather_api.core.cache import Cache, InMemoryTTLCache
from weather_api.weather.schemas import CityWeather

type WeatherCache = Cache[int, CityWeather]
"""Current Weather keyed by the provider's city id."""


class InMemoryWeatherCache(InMemoryTTLCache[int, CityWeather]):
    pass
