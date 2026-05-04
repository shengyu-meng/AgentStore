from __future__ import annotations

import json
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from redo_reflection.models import Event, stable_id
from redo_reflection.privacy import redact_text


def _event_from_session_record(record: dict[str, Any], idx: int, max_chars: int) -> Event:
    title = str(record.get("title") or record.get("name") or record.get("session_title") or "Hermes session")
    preview = str(record.get("preview") or record.get("summary") or record.get("text") or record.get("content") or "")
    timestamp = str(record.get("last_active") or record.get("updated_at") or record.get("timestamp") or datetime.now(timezone.utc).isoformat())
    sid = str(record.get("id") or record.get("session_id") or stable_id(title, preview, str(idx)))
    return Event(
        id=stable_id("hermes", sid, str(idx)),
        source="hermes",
        timestamp=timestamp,
        kind="session",
        title=redact_text(title, max_chars=120),
        text=redact_text(preview, max_chars=max_chars),
        actor="user",
        metadata={"session_id": sid},
    )


def _parse_export_file(path: Path, max_chars: int) -> list[Event]:
    text = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
    events: list[Event] = []
    if not text.strip():
        return events
    # JSONL first.
    for idx, line in enumerate(text.splitlines()):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if isinstance(obj, dict):
            # If this is a message record, normalize it. If it is a session record, same path.
            role = str(obj.get("role") or obj.get("actor") or "user")
            content = obj.get("content") or obj.get("text") or obj.get("preview") or obj.get("summary") or ""
            title = obj.get("title") or obj.get("session_title") or obj.get("name") or "Hermes event"
            ts = obj.get("timestamp") or obj.get("created_at") or obj.get("updated_at") or datetime.now(timezone.utc).isoformat()
            if content or title:
                events.append(Event(
                    id=stable_id("hermes-export", str(obj.get("id") or idx), str(content)[:80]),
                    source="hermes",
                    timestamp=str(ts),
                    kind=str(obj.get("kind") or "message"),
                    title=redact_text(str(title), max_chars=120),
                    text=redact_text(str(content), max_chars=max_chars),
                    actor=role,
                    metadata={"raw_type": "export_record"},
                ))
    if events:
        return events
    # JSON array fallback.
    try:
        obj = json.loads(text)
        if isinstance(obj, list):
            return [_event_from_session_record(x, i, max_chars) for i, x in enumerate(obj) if isinstance(x, dict)]
    except Exception:
        pass
    return events


def _parse_sessions_list(stdout: str, max_chars: int) -> list[Event]:
    events: list[Event] = []
    lines = [ln.rstrip() for ln in stdout.splitlines() if ln.strip()]
    for idx, line in enumerate(lines):
        if idx == 0 or set(line.strip()) <= {"─", "-"}:
            continue
        # Hermes sessions list is table-ish. Keep conservative: title first 32 chars, preview middle.
        parts = [p for p in line.split("  ") if p.strip()]
        title = parts[0].strip() if parts else "Hermes session"
        preview = " ".join(parts[1:-2]).strip() if len(parts) > 3 else " ".join(parts[1:]).strip()
        events.append(Event(
            id=stable_id("hermes-list", line, str(idx)),
            source="hermes",
            timestamp=datetime.now(timezone.utc).isoformat(),
            kind="session_list_item",
            title=redact_text(title, 120),
            text=redact_text(preview, max_chars),
            actor="user",
            metadata={"parser": "sessions_list"},
        ))
    return events


def collect_hermes_events(profile: str = "default", days: int = 1, export_path: str | None = None, max_chars: int = 180) -> list[Event]:
    """Collect Hermes session events.

    Strategy:
    1. If export_path is supplied, parse it.
    2. Try `hermes --profile <profile> sessions export <tmp>` and parse.
    3. Fallback to `hermes --profile <profile> sessions list` table preview.

    The `days` parameter is currently advisory because Hermes CLI export may not support date filtering.
    Analyzer handles recency conservatively from whatever input is supplied.
    """
    if export_path:
        return _parse_export_file(Path(export_path).expanduser(), max_chars=max_chars)

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "hermes-sessions.jsonl"
        cmd = ["hermes", "--profile", profile, "sessions", "export", str(out)]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if proc.returncode == 0 and out.exists():
                events = _parse_export_file(out, max_chars=max_chars)
                if events:
                    return events
        except Exception:
            pass

    try:
        proc = subprocess.run(["hermes", "--profile", profile, "sessions", "list"], capture_output=True, text=True, timeout=30)
        if proc.returncode == 0:
            return _parse_sessions_list(proc.stdout, max_chars=max_chars)
    except Exception:
        pass
    return []
