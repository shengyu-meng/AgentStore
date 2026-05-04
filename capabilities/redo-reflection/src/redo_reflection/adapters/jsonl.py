from __future__ import annotations

from pathlib import Path
from redo_reflection.io import read_events_jsonl
from redo_reflection.models import Event


def load_jsonl(path: str | Path) -> list[Event]:
    """Load normalized events from JSONL.

    Accepted fields: id, source, timestamp, kind, title, text/content, actor/role, metadata.
    """
    return read_events_jsonl(path)
