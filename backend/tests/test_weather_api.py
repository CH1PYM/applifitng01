def test_returns_weather_for_known_city(client):
    response = client.get("/api/weather", params={"city": "Prague,CZ"})

    assert response.status_code == 200
    body = response.json()
    assert body["city"] == {"owm_id": 3067696, "name": "Prague", "country": "CZ", "lat": 50.088, "lon": 14.4208}
    assert body["weather"]["temp"] == 8.41
    assert body["weather"]["sunrise"].endswith("+01:00")


def test_unknown_city_is_404_problem(client):
    response = client.get("/api/weather", params={"city": "Atlantis123"})

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["type"] == "/problems/city-not-recognised"


def test_provider_outage_is_502(client, provider):
    provider.down = True

    response = client.get("/api/weather", params={"city": "Prague,CZ"})

    assert response.status_code == 502
    assert response.json()["type"] == "/problems/weather-provider-unavailable"


def test_missing_or_blank_city_is_422(client):
    assert client.get("/api/weather").status_code == 422
    assert client.get("/api/weather", params={"city": "   "}).status_code == 422
