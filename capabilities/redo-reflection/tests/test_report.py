from redo_reflection.analyzer import analyze_events
from redo_reflection.models import Event
from redo_reflection.report import render_markdown


def test_report_renders_markdown():
    events = [Event(id="1", source="test", timestamp="now", kind="message", title="提醒", text="每天提醒我复盘，可以做 cron")]
    ops = analyze_events(events, min_score=30)
    md = render_markdown(ops)
    assert "Redo Reflection Report" in md
    assert "proposal-only" in md
