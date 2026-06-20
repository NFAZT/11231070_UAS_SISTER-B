from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventIn(BaseModel):
    topic: str = Field(min_length=1, max_length=120)
    event_id: str = Field(min_length=1, max_length=200)
    timestamp: datetime
    source: str = Field(min_length=1, max_length=120)
    payload: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(extra="forbid")

    @field_validator("topic", "event_id", "source")
    @classmethod
    def strip_fields(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("field cannot be empty")
        return value


class BatchIn(BaseModel):
    events: List[EventIn] = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class EventOut(BaseModel):
    id: int
    topic: str
    event_id: str
    timestamp: str
    source: str
    payload: Dict[str, Any]
    ingested_at: str


class StatsOut(BaseModel):
    received: int
    unique_processed: int
    duplicate_dropped: int
    topics: int
    uptime: float
    queued: int
