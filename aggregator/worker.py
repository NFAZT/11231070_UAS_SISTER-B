from __future__ import annotations

import asyncio
import json
import os
import threading
import time
from dataclasses import dataclass
from queue import Empty, Queue
from typing import Optional
from db import Storage
try:
    import redis  # type: ignore
except Exception:  # pragma: no cover
    redis = None


class MemoryQueue:
    def __init__(self) -> None:
        self._queue: Queue[str] = Queue()

    def push(self, item: str) -> None:
        self._queue.put(item)

    def pop(self, timeout: float = 1.0) -> Optional[str]:
        try:
            return self._queue.get(timeout=timeout)
        except Empty:
            return None

    def size(self) -> int:
        return self._queue.qsize()


class RedisQueue:
    def __init__(self, url: str, key: str) -> None:
        if redis is None:
            raise RuntimeError("redis package is not installed")
        self._client = redis.Redis.from_url(url, decode_responses=True)
        self._key = key

    def push(self, item: str) -> None:
        self._client.rpush(self._key, item)

    def pop(self, timeout: float = 1.0) -> Optional[str]:
        result = self._client.blpop(self._key, timeout=timeout)
        if result is None:
            return None
        _, payload = result
        return payload

    def size(self) -> int:
        return int(self._client.llen(self._key))


@dataclass
class WorkerHub:
    queue_backend: object
    workers: list[threading.Thread]
    stop_flag: threading.Event


def build_queue() -> object:
    broker_url = os.getenv("REDIS_URL", "").strip()
    queue_key = os.getenv("QUEUE_KEY", "log-events")
    if broker_url and redis is not None:
        return RedisQueue(broker_url, queue_key)
    return MemoryQueue()


def start_workers(storage, queue_backend, count: int = 2) -> WorkerHub:
    stop_flag = threading.Event()
    workers: list[threading.Thread] = []

    def loop(worker_no: int) -> None:
        while not stop_flag.is_set():
            item = queue_backend.pop(timeout=0.5)
            if not item:
                continue
            try:
                payload = json.loads(item)
                storage.process_event(payload)
            except Exception:
                continue

    for idx in range(max(1, count)):
        thread = threading.Thread(target=loop, args=(idx,), daemon=True)
        thread.start()
        workers.append(thread)

    return WorkerHub(queue_backend=queue_backend, workers=workers, stop_flag=stop_flag)


def stop_workers(hub: Optional[WorkerHub]) -> None:
    if not hub:
        return
    hub.stop_flag.set()
    for thread in hub.workers:
        thread.join(timeout=1.0)
