import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from weather_api.core.cache import InMemoryTTLCache
from weather_api.core.config import Settings
from weather_api.forecast.client import parse_forecast
from weather_api.forecast.daily import ThreeHourlyForecast
from weather_api.forecast.dependencies import get_forecast_service
from weather_api.forecast.service import ForecastService
from weather_api.main import create_app
from weather_api.weather.cache import InMemoryWeatherCache
from weather_api.weather.client import parse_current_weather
from weather_api.weather.dependencies import get_weather_service
from weather_api.weather.errors import CityNotRecognised, WeatherProviderUnavailable
from weather_api.weather.schemas import CityWeather
from weather_api.weather.service import WeatherService

ADMIN_TOKEN = "test-admin-token"
FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def city_weather(owm_id: int, name: str, country: str) -> CityWeather:
    payload = load_fixture("openweather_prague.json")
    payload |= {"id": owm_id, "name": name}
    payload["sys"]["country"] = country
    return parse_current_weather(payload)


class FakeWeatherProvider:
    """In-memory stand-in for OpenWeather; ids listed in `failing` raise an outage."""

    def __init__(self, known: list[CityWeather]) -> None:
        self.by_name_index = {f"{c.city.name},{c.city.country}".lower(): c for c in known}
        self.by_id_index = {c.city.owm_id: c for c in known}
        self.failing: set[int] = set()
        self.down = False
        self.calls = 0

    async def by_name(self, name: str) -> CityWeather:
        self.calls += 1
        if self.down:
            raise WeatherProviderUnavailable("down")
        try:
            return self.by_name_index[name.lower()]
        except KeyError:
            raise CityNotRecognised(f"unknown {name}") from None

    async def by_owm_id(self, owm_id: int) -> CityWeather:
        self.calls += 1
        if self.down or owm_id in self.failing:
            raise WeatherProviderUnavailable("down")
        return self.by_id_index[owm_id]


class FakeForecastProvider:
    """Serves the recorded Prague forecast for every id listed in `known`."""

    def __init__(self, known: list[CityWeather]) -> None:
        recorded = parse_forecast(load_fixture("openweather_forecast_prague.json"))
        self.by_id_index = {
            c.city.owm_id: ThreeHourlyForecast(city=c.city, utc_offset=recorded.utc_offset, slots=recorded.slots)
            for c in known
        }
        self.down = False
        self.calls = 0

    async def by_owm_id(self, owm_id: int) -> ThreeHourlyForecast:
        self.calls += 1
        if self.down:
            raise WeatherProviderUnavailable("down")
        try:
            return self.by_id_index[owm_id]
        except KeyError:
            raise CityNotRecognised(f"unknown id {owm_id}") from None


PRAGUE = city_weather(3067696, "Prague", "CZ")
BARCELONA = city_weather(3128760, "Barcelona", "ES")
BANFF = city_weather(5892532, "Banff", "CA")
DUBAI = city_weather(292223, "Dubai", "AE")
BRNO = city_weather(3078610, "Brno", "CZ")


@pytest.fixture
def provider() -> FakeWeatherProvider:
    return FakeWeatherProvider([PRAGUE, BARCELONA, BANFF, DUBAI, BRNO])


@pytest.fixture
def forecast_provider() -> FakeForecastProvider:
    return FakeForecastProvider([PRAGUE, BARCELONA, BANFF, DUBAI, BRNO])


@pytest.fixture
def client(
    tmp_path: Path, provider: FakeWeatherProvider, forecast_provider: FakeForecastProvider
) -> Iterator[TestClient]:
    settings = Settings(
        openweather_api_key="unused",
        admin_token=ADMIN_TOKEN,
        db_path=tmp_path / "weather.db",
    )
    app = create_app(settings)
    service = WeatherService(provider, InMemoryWeatherCache(ttl_seconds=600, max_size=100))
    app.dependency_overrides[get_weather_service] = lambda: service
    forecast = ForecastService(forecast_provider, InMemoryTTLCache(ttl_seconds=600, max_size=100))
    app.dependency_overrides[get_forecast_service] = lambda: forecast
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def admin() -> dict[str, str]:
    return {"Authorization": f"Bearer {ADMIN_TOKEN}"}
