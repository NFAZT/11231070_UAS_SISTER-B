from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from main import create_app

def test_database_file_keeps_data_after_app_recreate(tmp_path, monkeypatch):
    db_file = tmp_path / "persist.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.delenv("REDIS_URL", raising=False)
    monkeypatch.setenv("WORKER_COUNT", "1")

    app1 = create_app()
    with TestClient(app1) as client1:
        client1.post("/publish", json={
            "topic": "orders",
            "event_id": "persist-1",
            "timestamp": "2026-06-16T00:00:00Z",
            "source": "publisher",
            "payload": {}
        })

    app2 = create_app()
    with TestClient(app2) as client2:
        response = client2.get("/events")
        rows = response.json()
        assert any(row["event_id"] == "persist-1" for row in rows)
