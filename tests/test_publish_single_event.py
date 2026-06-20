from __future__ import annotations

def test_publish_single_event_is_accepted(client):
    response = client.post("/publish", json={
        "topic": "orders",
        "event_id": "evt-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {"value": 1}
    })
    assert response.status_code == 200
    assert response.json()["accepted"] == 1
