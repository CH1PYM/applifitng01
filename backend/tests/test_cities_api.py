def test_lists_seeded_cities_with_weather(client):
    response = client.get("/api/cities")

    assert response.status_code == 200
    cities = response.json()
    assert [c["name"] for c in cities] == ["Prague", "Barcelona", "Banff", "Dubai"]
    assert all(c["weather"] is not None for c in cities)


def test_one_failing_city_does_not_break_the_list(client, provider):
    provider.failing = {5892532}  # Banff

    cities = {c["name"]: c for c in client.get("/api/cities").json()}

    assert cities["Banff"]["weather"] is None
    assert cities["Prague"]["weather"] is not None


def test_weather_is_cached_between_requests(client, provider):
    client.get("/api/cities")
    calls_after_first = provider.calls

    client.get("/api/cities")

    assert provider.calls == calls_after_first


def test_add_city_requires_admin_token(client):
    for headers in ({}, {"Authorization": "Bearer wrong"}):
        response = client.post("/api/cities", json={"name": "Brno,CZ"}, headers=headers)
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"


def test_add_city_saves_the_provider_name(client, admin):
    response = client.post("/api/cities", json={"name": "  brno,cz "}, headers=admin)

    assert response.status_code == 201
    assert response.json()["name"] == "Brno"
    assert response.json()["owm_id"] == 3078610
    assert "Brno" in [c["name"] for c in client.get("/api/cities").json()]


def test_add_unknown_city_is_404(client, admin):
    response = client.post("/api/cities", json={"name": "Atlantis123"}, headers=admin)

    assert response.status_code == 404
    assert response.json()["type"] == "/problems/city-not-recognised"


def test_add_duplicate_city_is_409(client, admin):
    response = client.post("/api/cities", json={"name": "Prague,CZ"}, headers=admin)

    assert response.status_code == 409
    assert response.json()["type"] == "/problems/city-already-saved"


def test_add_city_validates_body(client, admin):
    assert client.post("/api/cities", json={"name": ""}, headers=admin).status_code == 422
    assert client.post("/api/cities", json={}, headers=admin).status_code == 422


def test_delete_city(client, admin):
    prague_id = client.get("/api/cities").json()[0]["id"]

    response = client.delete(f"/api/cities/{prague_id}", headers=admin)

    assert response.status_code == 204
    assert "Prague" not in [c["name"] for c in client.get("/api/cities").json()]


def test_delete_requires_admin_token(client):
    assert client.delete("/api/cities/1").status_code == 401


def test_delete_missing_city_is_404(client, admin):
    response = client.delete("/api/cities/999", headers=admin)

    assert response.status_code == 404
    assert response.json()["type"] == "/problems/city-not-found"


def test_city_id_must_be_an_integer(client, admin):
    assert client.delete("/api/cities/1;DROP TABLE cities", headers=admin).status_code == 422
