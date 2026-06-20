from __future__ import annotations

from tests.conftest import wait_for_value

def test_events_endpoint_returns_saved_event(client):
    payload = {
        "topic": "search",
        "event_id": "s-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {"value": 5}
    }
    client.post("/publish", json=payload)
    wait_for_value(client, "unique_processed", 1)

    response = client.get("/events")
    assert response.status_code == 200
    rows = response.json()
    assert len(rows) >= 1
    assert rows[0]["event_id"] == "s-1"
