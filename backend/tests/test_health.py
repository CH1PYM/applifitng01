def test_health_is_ok_even_when_provider_is_down(client, provider):
    provider.down = True

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
