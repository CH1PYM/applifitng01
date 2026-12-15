from datetime import timedelta

import httpx2 as httpx
import pytest

from tests.conftest import load_fixture
from weather_api.forecast.client import OpenWeatherForecastClient
from weather_api.weather.errors import CityNotRecognised, WeatherProviderUnavailable

API_KEY = "secret-key"


def make_client(handler) -> OpenWeatherForecastClient:
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return OpenWeatherForecastClient(http, "https://owm.test/forecast", API_KEY)


async def test_parses_recorded_payload_and_asks_by_id_in_metric():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(request.url.params)
        return httpx.Response(200, json=load_fixture("openweather_forecast_prague.json"))

    result = await make_client(handler).by_owm_id(3067696)

    assert seen == {"id": "3067696", "appid": API_KEY, "units": "metric"}
    assert result.city.owm_id == 3067696
    assert result.city.country == "CZ"
    assert result.utc_offset == timedelta(hours=1)
    assert len(result.slots) == 40
    assert all(s.at.tzinfo is not None for s in result.slots)


async def test_provider_404_means_city_not_recognised():
    client = make_client(lambda _: httpx.Response(404, json={"cod": "404", "message": "city not found"}))

    with pytest.raises(CityNotRecognised):
        await client.by_owm_id(999)


async def test_unexpected_payload_means_provider_unavailable():
    client = make_client(lambda _: httpx.Response(200, json={"cod": "200", "list": "nope"}))

    with pytest.raises(WeatherProviderUnavailable):
        await client.by_owm_id(3067696)
