from __future__ import annotations

from tests.conftest import wait_for_value


def test_events_limit_parameter_is_respected(client):
    for i in range(3):
        client.post(
            "/publish",
            json={
                "topic": "orders",
                "event_id": f"limit-{i}",
                "timestamp": "2026-06-16T00:00:00Z",
                "source": "publisher",
                "payload": {"index": i},
            },
        )
    wait_for_value(client, "unique_processed", 3)

    rows = client.get("/events?limit=2").json()
    assert len(rows) == 2
