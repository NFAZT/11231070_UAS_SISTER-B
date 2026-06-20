from __future__ import annotations

import json
import os
import time
from typing import Iterable

import requests

from generator import make_batch


def post_batch(target: str, batch: list[dict]) -> None:
    response = requests.post(target, json={"events": batch}, timeout=30)
    response.raise_for_status()


def run() -> None:
    target = os.getenv("TARGET_URL", "http://aggregator:8080/publish")
    event_count = int(os.getenv("EVENT_COUNT", "1000"))
    duplicate_rate = float(os.getenv("DUPLICATE_RATE", "0.3"))
    batch_size = int(os.getenv("BATCH_SIZE", "50"))
    pause = float(os.getenv("BATCH_PAUSE", "0"))

    remaining = event_count
    sent = 0
    while remaining > 0:
        current = min(batch_size, remaining)
        batch = make_batch(current, duplicate_rate=duplicate_rate)
        post_batch(target, batch)
        sent += len(batch)
        remaining -= current
        if pause:
            time.sleep(pause)

    print(json.dumps({"sent": sent, "target": target}))


if __name__ == "__main__":
    run()
