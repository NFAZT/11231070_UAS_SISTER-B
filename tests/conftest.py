from __future__ import annotations

import time

import pytest
from fastapi.testclient import TestClient

from main import create_app

@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "app.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.delenv("REDIS_URL", raising=False)
    monkeypatch.setenv("WORKER_COUNT", "2")
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


def wait_for_value(client, key: str, expected: int, timeout: float = 5.0):
    end = time.time() + timeout
    while time.time() < end:
        data = client.get("/stats").json()
        if int(data.get(key, 0)) >= expected:
            return data
        time.sleep(0.05)
    return client.get("/stats").json()
