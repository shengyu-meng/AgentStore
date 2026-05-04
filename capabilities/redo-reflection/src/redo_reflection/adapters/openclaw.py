from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from redo_reflection.models import Event, stable_id
from redo_reflection.privacy import redact_text


def collect_openclaw_events(root: str | None = None, days: int = 1, max_chars: int = 180) -> list[Event]:
    """Conservatively collect OpenClaw-like session records.

    This adapter is intentionally generic. It scans likely JSON/JSONL/MD session or memory files
    under a provided root and emits short redacted events. It does not assume private OpenClaw internals.
    """
    candidates = []
    if root:
        candidates.append(Path(root).expanduser())
    candidates.extend([
        Path.home() / ".openclaw" / "sessions",
        Path.home() / ".openclaw" / "workspace" / "memory",
    ])
    events: list[Event] = []
    for base in candidates:
        if not base.exists():
            continue
        for p in list(base.rglob("*.jsonl"))[:200] + list(base.rglob("*.json"))[:200] + list(base.rglob("*.md"))[:200]:
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            if not text.strip():
                continue
            title = p.stem
            snippet = " ".join(text.split())[:max_chars]
            events.append(Event(
                id=stable_id("openclaw", str(p), snippet[:80]),
                source="openclaw",
                timestamp=datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat(),
                kind="file",
                title=redact_text(title, 120),
                text=redact_text(snippet, max_chars=max_chars),
                actor="user",
                metadata={"path": str(p)},
            ))
    return events
