from __future__ import annotations

from tests.conftest import wait_for_value

def test_events_can_be_filtered_by_topic(client):
    client.post("/publish", json={
        "topic": "auth",
        "event_id": "a-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {}
    })
    client.post("/publish", json={
        "topic": "billing",
        "event_id": "b-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {}
    })
    wait_for_value(client, "unique_processed", 2)

    response = client.get("/events?topic=auth")
    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 1
    assert rows[0]["topic"] == "auth"
