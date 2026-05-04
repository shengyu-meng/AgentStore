from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any
import hashlib
import json


def stable_id(*parts: str, length: int = 12) -> str:
    h = hashlib.sha256("|".join(parts).encode("utf-8", "ignore")).hexdigest()
    return h[:length]


@dataclass
class Event:
    """Normalized agent activity event.

    This intentionally stores a short text field, not raw transcripts by default.
    Adapters should redact and truncate before constructing events unless the user
    explicitly opts into raw data.
    """

    id: str
    source: str
    timestamp: str
    kind: str
    title: str = ""
    text: str = ""
    actor: str = "user"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Event":
        return cls(
            id=str(data.get("id") or stable_id(json.dumps(data, ensure_ascii=False))),
            source=str(data.get("source") or "unknown"),
            timestamp=str(data.get("timestamp") or datetime.now(timezone.utc).isoformat()),
            kind=str(data.get("kind") or "message"),
            title=str(data.get("title") or ""),
            text=str(data.get("text") or data.get("content") or ""),
            actor=str(data.get("actor") or data.get("role") or "user"),
            metadata=dict(data.get("metadata") or {}),
        )


@dataclass
class Evidence:
    event_id: str
    title: str
    snippet: str
    timestamp: str = ""
    source: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Opportunity:
    id: str
    category: str
    title: str
    summary: str
    score: float
    risk: str
    user_burden: str
    estimated_leverage: str
    next_action: str
    evidence: list[Evidence] = field(default_factory=list)
    rationale: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["score"] = round(float(self.score), 2)
        return d
