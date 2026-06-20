from __future__ import annotations

def test_publish_rejects_extra_fields(client):
    response = client.post("/publish", json={
        "topic": "orders",
        "event_id": "evt-extra",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {},
        "extra": "not-allowed"
    })
    assert response.status_code == 422
