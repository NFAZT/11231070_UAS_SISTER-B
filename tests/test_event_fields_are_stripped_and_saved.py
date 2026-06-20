from __future__ import annotations

from tests.conftest import wait_for_value


def test_event_fields_are_stripped_before_storage(client):
    client.post(
        "/publish",
        json={
            "topic": "  auth  ",
            "event_id": "  trim-1  ",
            "timestamp": "2026-06-16T00:00:00Z",
            "source": "  publisher  ",
            "payload": {},
        },
    )
    wait_for_value(client, "unique_processed", 1)
    rows = client.get("/events").json()
    assert rows[0]["topic"] == "auth"
    assert rows[0]["event_id"] == "trim-1"
    assert rows[0]["source"] == "publisher"
