from __future__ import annotations

from publisher.generator import make_batch

def test_publisher_generator_can_create_duplicates():
    batch = make_batch(20, duplicate_rate=0.5)
    assert len(batch) == 20
    unique_pairs = {(item["topic"], item["event_id"]) for item in batch}
    assert len(unique_pairs) < 20
