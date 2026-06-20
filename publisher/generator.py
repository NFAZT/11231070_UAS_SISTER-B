from __future__ import annotations

import random
import uuid
from datetime import datetime, timezone
from typing import Iterable, List

TOPICS = ["auth", "billing", "orders", "search", "infra"]


def make_event(index: int, topic: str | None = None) -> dict:
    topic = topic or random.choice(TOPICS)
    return {
        "topic": topic,
        "event_id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "publisher",
        "payload": {
            "index": index,
            "value": random.randint(1, 1000),
            "flag": random.choice([True, False]),
        },
    }


def make_batch(size: int, duplicate_rate: float = 0.3) -> list[dict]:
    size = max(1, size)
    duplicate_rate = max(0.0, min(duplicate_rate, 0.9))
    unique_count = max(1, int(size * (1.0 - duplicate_rate)))
    uniques = [make_event(i) for i in range(unique_count)]
    items = list(uniques)
    while len(items) < size:
        base = random.choice(uniques).copy()
        base["payload"] = dict(base["payload"])
        items.append(base)
    random.shuffle(items)
    return items
