from __future__ import annotations

from tests.conftest import wait_for_value

def test_duplicate_event_is_counted_once(client):
    body = {
        "topic": "orders",
        "event_id": "dup-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {"value": 1}
    }
    assert client.post("/publish", json=body).status_code == 200
    assert client.post("/publish", json=body).status_code == 200

    stats = wait_for_value(client, "received", 2)
    assert stats["unique_processed"] == 1
    assert stats["duplicate_dropped"] == 1
