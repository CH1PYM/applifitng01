import logging

import httpx2 as httpx
import pytest

from tests.conftest import load_fixture
from weather_api.weather.client import OpenWeatherClient
from weather_api.weather.errors import CityNotRecognised, WeatherProviderUnavailable

API_KEY = "secret-key"


def make_client(handler) -> OpenWeatherClient:
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return OpenWeatherClient(http, "https://owm.test/weather", API_KEY)


async def test_parses_payload_and_always_asks_for_metric():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(request.url.params)
        return httpx.Response(200, json=load_fixture("openweather_prague.json"))

    result = await make_client(handler).by_name("Prague,CZ")

    assert seen == {"q": "Prague,CZ", "appid": API_KEY, "units": "metric"}
    assert result.city.owm_id == 3067696
    assert result.weather.wind_speed == 7.72
    assert result.weather.sunrise.isoformat() == "2026-12-15T07:54:35+01:00"


async def test_provider_404_means_city_not_recognised():
    client = make_client(lambda _: httpx.Response(404, json={"cod": "404", "message": "city not found"}))

    with pytest.raises(CityNotRecognised):
        await client.by_name("Atlantis123")


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(500),
        httpx.Response(401, json={"cod": 401}),
        httpx.Response(200, json={"unexpected": True}),
        httpx.Response(200, content=b"not json"),
    ],
)
async def test_provider_failures_become_unavailable(response):
    with pytest.raises(WeatherProviderUnavailable):
        await make_client(lambda _: response).by_owm_id(1)


async def test_network_error_does_not_leak_api_key(caplog):
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"cannot connect to {request.url}")

    with caplog.at_level(logging.DEBUG), pytest.raises(WeatherProviderUnavailable) as exc_info:
        await make_client(handler).by_owm_id(1)

    assert API_KEY not in caplog.text
    assert API_KEY not in str(exc_info.value)
