from __future__ import annotations

def test_stats_endpoint_has_required_fields(client):
    response = client.get("/stats")
    assert response.status_code == 200
    stats = response.json()
    required = {"received", "unique_processed", "duplicate_dropped", "topics", "uptime", "queued"}
    assert required.issubset(stats.keys())
