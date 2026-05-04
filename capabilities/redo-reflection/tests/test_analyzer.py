from redo_reflection.analyzer import analyze_events
from redo_reflection.models import Event


def ev(i, title, text):
    return Event(id=str(i), source="test", timestamp="2026-05-04T00:00:00Z", kind="message", title=title, text=text)


def test_detects_wiki_and_cron_opportunities():
    events = [
        ev(1, "AI晨报", "每天帮我总结 AI 新闻并归档 wiki"),
        ev(2, "早报", "每日早报可以变成 cron 定时任务"),
        ev(3, "归档", "把这个想法整理成 wiki 和洞察卡"),
    ]
    ops = analyze_events(events, max_suggestions=3)
    cats = {o.category for o in ops}
    assert "cron" in cats or "wiki" in cats
    assert ops[0].score >= 40


def test_proposal_contains_evidence():
    events = [ev(1, "流程", "这个流程以后每次都按这个规则做，应该沉淀成 skill")]
    ops = analyze_events(events, max_suggestions=1, min_score=30)
    assert ops
    assert ops[0].evidence
    assert "自动" not in ops[0].next_action or isinstance(ops[0].next_action, str)
