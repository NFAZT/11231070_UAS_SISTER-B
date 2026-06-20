from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from typing import Any, Iterable, List

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from db import Storage, ensure_parent_dir
from models import EventIn, BatchIn
from worker import build_queue, start_workers, stop_workers

def _parse_single_or_batch(payload: Any) -> list[dict]:
    if isinstance(payload, dict) and "events" in payload:
        data = BatchIn.model_validate(payload)
        return [event.model_dump(mode="json") for event in data.events]
    if isinstance(payload, list):
        data = BatchIn.model_validate({"events": payload})
        return [event.model_dump(mode="json") for event in data.events]
    data = EventIn.model_validate(payload)
    return [data.model_dump(mode="json")]


def create_app() -> FastAPI:
    app = FastAPI(title="Log Aggregator Gateway", version="1.0.0")
    started_at = time.time()

    database_url = os.getenv("DATABASE_URL", "sqlite:///./data/app.db")
    ensure_parent_dir(database_url)
    storage = Storage(database_url)
    queue_backend = build_queue()
    worker_count = int(os.getenv("WORKER_COUNT", "2"))
    hub = start_workers(storage, queue_backend, worker_count)

    app.state.storage = storage
    app.state.queue = queue_backend
    app.state.hub = hub
    app.state.started_at = started_at

    @app.on_event("shutdown")
    def _shutdown() -> None:
        stop_workers(app.state.hub)

    @app.get("/health")
    def health() -> dict:
        return {"ok": True, "service": "aggregator"}

    @app.post("/publish")
    async def publish(request: Request):
        try:
            payload = await request.json()
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON body")

        try:
            events = _parse_single_or_batch(payload)
        except Exception as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        for event in events:
            app.state.storage.enqueue_counter(1)
            app.state.queue.push(json.dumps(event, ensure_ascii=False))

        return {"accepted": len(events)}

    @app.get("/events")
    def get_events(topic: str | None = None, limit: int = 100):
        limit = max(1, min(limit, 1000))
        return app.state.storage.fetch_events(topic=topic, limit=limit)

    @app.get("/stats")
    def get_stats():
        uptime = time.time() - app.state.started_at
        queue_size = 0
        try:
            queue_size = app.state.queue.size()
        except Exception:
            queue_size = 0
        return app.state.storage.fetch_stats(queue_size=queue_size, uptime=uptime)

    @app.get("/metrics")
    def metrics():
        stats = get_stats()
        lines = [
            f"aggregator_received {stats['received']}",
            f"aggregator_unique_processed {stats['unique_processed']}",
            f"aggregator_duplicate_dropped {stats['duplicate_dropped']}",
            f"aggregator_topics {stats['topics']}",
        ]
        return JSONResponse({"prometheus": "\n".join(lines)})

    return app


app = create_app()
