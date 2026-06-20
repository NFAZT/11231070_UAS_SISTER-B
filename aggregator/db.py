from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional

from sqlalchemy import (
    JSON,
    BigInteger,
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
    create_engine,
    func,
    select,
    text,
    update,
)

metadata = MetaData()

processed_events = Table(
    "processed_events",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("topic", String(120), nullable=False),
    Column("event_id", String(200), nullable=False),
    Column("timestamp", Text, nullable=False),
    Column("source", String(120), nullable=False),
    Column("payload_json", Text, nullable=False),
    Column("ingested_at", Text, nullable=False),
    UniqueConstraint("topic", "event_id", name="uq_processed_topic_event"),
)

stats = Table(
    "stats",
    metadata,
    Column("key", String(64), primary_key=True),
    Column("val", BigInteger, nullable=False, server_default=text("0")),
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Storage:
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url, future=True, pool_pre_ping=True)
        self.bootstrap()

    def bootstrap(self) -> None:
        metadata.create_all(self.engine)
        with self.engine.begin() as conn:
            from sqlalchemy.dialects.postgresql import insert as pg_insert
            from sqlalchemy.dialects.sqlite import insert as sqlite_insert
            for name in ("received", "unique_processed", "duplicate_dropped"):
                if self.engine.dialect.name == "sqlite":
                    stmt = (
                        sqlite_insert(stats)
                        .values(key=name, val=0)
                        .on_conflict_do_nothing(index_elements=["key"])
                    )

                else:
                    stmt = (
                        pg_insert(stats)
                        .values(key=name, val=0)
                        .on_conflict_do_nothing(index_elements=["key"])
                    )

                conn.execute(stmt)

    def enqueue_counter(self, amount: int = 1) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                update(stats)
                .where(stats.c.key == "received")
                .values(val=stats.c.val + amount)
            )

    def process_event(self, event: dict) -> bool:
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        from sqlalchemy.dialects.sqlite import insert as sqlite_insert

        payload = json.dumps(event["payload"], ensure_ascii=False, separators=(",", ":"))
        inserted = False
        with self.engine.begin() as conn:
            ins = (
                sqlite_insert(processed_events)
                if self.engine.dialect.name == "sqlite"
                else pg_insert(processed_events)
            )
            stmt = ins.values(
                topic=event["topic"],
                event_id=event["event_id"],
                timestamp=event["timestamp"],
                source=event["source"],
                payload_json=payload,
                ingested_at=_utc_now(),
            )
            stmt = stmt.on_conflict_do_nothing(index_elements=["topic", "event_id"])
            stmt = stmt.returning(processed_events.c.id)
            result = conn.execute(stmt)
            inserted = result.first() is not None
            target_key = "unique_processed" if inserted else "duplicate_dropped"
            conn.execute(
                update(stats)
                .where(stats.c.key == target_key)
                .values(val=stats.c.val + 1)
            )
        return inserted

    def fetch_events(self, topic: Optional[str] = None, limit: int = 100):
        from sqlalchemy import desc
        with self.engine.begin() as conn:
            stmt = select(processed_events).order_by(desc(processed_events.c.id)).limit(limit)
            if topic:
                stmt = stmt.where(processed_events.c.topic == topic)
            rows = conn.execute(stmt).mappings().all()
            return [self._normalize_row(row) for row in rows]

    def fetch_stats(self, queue_size: int = 0, uptime: float = 0.0):
        with self.engine.begin() as conn:
            rows = conn.execute(select(stats.c.key, stats.c.val)).all()
            data = {k: int(v) for k, v in rows}
            topic_count = conn.execute(
                select(func.count()).select_from(
                    select(processed_events.c.topic).distinct().subquery()
                )
            ).scalar_one()
        data["topics"] = int(topic_count)
        data["uptime"] = float(uptime)
        data["queued"] = int(queue_size)
        return data

    def count_queue(self) -> int:
        return 0

    @staticmethod
    def _normalize_row(row) -> dict:
        payload = row["payload_json"]
        try:
            payload_obj = json.loads(payload)
        except Exception:
            payload_obj = {"raw": payload}
        return {
            "id": int(row["id"]),
            "topic": row["topic"],
            "event_id": row["event_id"],
            "timestamp": row["timestamp"],
            "source": row["source"],
            "payload": payload_obj,
            "ingested_at": row["ingested_at"],
        }


def ensure_parent_dir(database_url: str) -> None:
    if database_url.startswith("sqlite:///"):
        raw = database_url.replace("sqlite:///", "", 1)
        if raw not in (":memory:", ""):
            Path(raw).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
