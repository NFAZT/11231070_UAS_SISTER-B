from __future__ import annotations

from publisher.generator import make_batch


def test_publisher_batch_generation_returns_requested_size():
    batch = make_batch(7, duplicate_rate=0.25)
    assert len(batch) == 7
    assert all("topic" in item for item in batch)
    assert all("event_id" in item for item in batch)
