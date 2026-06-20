from __future__ import annotations


def test_stats_include_uptime_and_queue(client):
    stats = client.get("/stats").json()
    assert isinstance(stats["uptime"], float)
    assert isinstance(stats["queued"], int)
    assert stats["queued"] >= 0
