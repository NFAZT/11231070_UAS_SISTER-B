from __future__ import annotations

def test_publish_batch_events_is_accepted(client):
    response = client.post("/publish", json={
        "events": [
            {
                "topic": "billing",
                "event_id": "b-1",
                "timestamp": "2026-06-16T00:00:00Z",
                "source": "publisher",
                "payload": {"value": 10}
            },
            {
                "topic": "billing",
                "event_id": "b-2",
                "timestamp": "2026-06-16T00:01:00Z",
                "source": "publisher",
                "payload": {"value": 11}
            }
        ]
    })
    assert response.status_code == 200
    assert response.json()["accepted"] == 2
