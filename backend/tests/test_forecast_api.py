from datetime import date, timedelta


def test_returns_five_consecutive_local_days(client):
    response = client.get("/api/forecast/3067696")

    assert response.status_code == 200
    body = response.json()
    assert body["city"]["name"] == "Prague"
    days = [date.fromisoformat(d["date"]) for d in body["days"]]
    assert days == [date(2026, 12, 15) + timedelta(days=i) for i in range(5)]
    for day in body["days"]:
        assert day["temp_min"] <= day["temp_max"]
        assert 0 <= day["precipitation_probability"] <= 1
        assert day["icon"]


def test_second_request_is_served_from_cache(client, forecast_provider):
    client.get("/api/forecast/3067696")
    client.get("/api/forecast/3067696")

    assert forecast_provider.calls == 1


def test_unknown_city_is_404_problem(client):
    response = client.get("/api/forecast/1")

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["type"] == "/problems/city-not-recognised"


def test_provider_outage_is_502_and_not_cached(client, forecast_provider):
    forecast_provider.down = True
    assert client.get("/api/forecast/3067696").status_code == 502

    forecast_provider.down = False
    assert client.get("/api/forecast/3067696").status_code == 200


def test_non_positive_id_is_422(client):
    assert client.get("/api/forecast/0").status_code == 422
    assert client.get("/api/forecast/prague").status_code == 422
