from __future__ import annotations

import json
from pathlib import Path
from .models import Event


def read_events_jsonl(path: str | Path) -> list[Event]:
    events: list[Event] = []
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(str(p))
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        data = json.loads(line)
        events.append(Event.from_dict(data))
    return events


def write_events_jsonl(events: list[Event], path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        for ev in events:
            f.write(json.dumps(ev.to_dict(), ensure_ascii=False) + "\n")
    return p


def write_json(data, path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return p
