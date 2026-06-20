from __future__ import annotations


def test_publish_rejects_empty_batch(client):
    response = client.post("/publish", json={"events": []})
    assert response.status_code == 422
