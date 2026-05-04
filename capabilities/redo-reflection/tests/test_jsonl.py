from redo_reflection.io import write_events_jsonl, read_events_jsonl
from redo_reflection.models import Event


def test_jsonl_roundtrip(tmp_path):
    path = tmp_path / "events.jsonl"
    events = [Event(id="1", source="test", timestamp="now", kind="message", title="t", text="hello")]
    write_events_jsonl(events, path)
    loaded = read_events_jsonl(path)
    assert len(loaded) == 1
    assert loaded[0].title == "t"
