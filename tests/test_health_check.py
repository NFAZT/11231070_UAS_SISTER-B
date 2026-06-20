from __future__ import annotations

def test_health_endpoint_works(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["service"] == "aggregator"
