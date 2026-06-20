from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from tests.conftest import wait_for_value

def test_concurrent_publish_only_saves_one_copy(client):
    body = {
        "topic": "orders",
        "event_id": "race-1",
        "timestamp": "2026-06-16T00:00:00Z",
        "source": "publisher",
        "payload": {}
    }

    storage = client.app.state.storage

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda _: storage.process_event(body), range(12)))

    assert sum(1 for item in results if item) == 1
    stats = wait_for_value(client, "unique_processed", 1)
    assert stats["duplicate_dropped"] == 11
