from __future__ import annotations


def test_metrics_endpoint_returns_prometheus_block(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    body = response.json()
    assert "prometheus" in body
    assert "aggregator_received" in body["prometheus"]
    assert "aggregator_unique_processed" in body["prometheus"]
