from __future__ import annotations

def test_publish_rejects_invalid_payload(client):
    response = client.post("/publish", json={"topic": "orders"})
    assert response.status_code in (400, 422)
