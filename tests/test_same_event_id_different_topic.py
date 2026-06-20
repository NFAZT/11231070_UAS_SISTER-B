from __future__ import annotations

from tests.conftest import wait_for_value

def test_same_event_id_in_different_topics_is_allowed(client):
    first = {
        "topic": "orders",
        "event_id": "shared-id",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {"value": 1}
    }
    second = {
        "topic": "billing",
        "event_id": "shared-id",
        "timestamp": "2026-06-16T00:01:00Z",
        "source": "publisher",
        "payload": {"value": 2}
    }
    client.post("/publish", json=first)
    client.post("/publish", json=second)

    stats = wait_for_value(client, "received", 2)
    assert stats["unique_processed"] == 2
