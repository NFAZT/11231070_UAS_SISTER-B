from __future__ import annotations

from tests.conftest import wait_for_value


def test_publish_batch_with_duplicate_items_counts_one_unique(client):
    shared = {
        "topic": "billing",
        "event_id": "batch-dup-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {"value": 10},
    }
    response = client.post("/publish", json={"events": [shared, shared]})
    assert response.status_code == 200
    assert response.json()["accepted"] == 2

    wait_for_value(client, "unique_processed", 1)
    stats = wait_for_value(client, "duplicate_dropped", 1)
    assert stats["unique_processed"] == 1
    assert stats["duplicate_dropped"] == 1
