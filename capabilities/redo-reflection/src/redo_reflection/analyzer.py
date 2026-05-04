from __future__ import annotations

from collections import defaultdict, Counter
from dataclasses import dataclass
import re
from typing import Iterable

from .models import Event, Evidence, Opportunity, stable_id
from .privacy import redact_text

CATEGORY_RULES: dict[str, dict[str, object]] = {
    "cron": {
        "label": "可定时化",
        "keywords": ["每天", "每日", "每周", "定时", "提醒", "早报", "日报", "晨报", "cron", "schedule", "daily", "weekly", "remind"],
        "next": "确认是否创建一个低风险 cron / reminder；先只做草案，不自动启用。",
    },
    "skill": {
        "label": "可技能化",
        "keywords": ["skill", "技能", "流程", "方法", "以后", "记住", "规则", "纠正", "每次", "SOP", "workflow"],
        "next": "把重复流程沉淀为 skill 草案，列出触发条件、步骤、坑和验收方式。",
    },
    "workflow": {
        "label": "可流程化/脚本化",
        "keywords": ["自动化", "脚本", "批量", "抓取", "整理", "生成", "发布", "下载", "转换", "deploy", "build", "pipeline"],
        "next": "先写一个可审计脚本或 workflow 草案，默认 dry-run，用户确认后再执行。",
    },
    "wiki": {
        "label": "可归档/wiki化",
        "keywords": ["wiki", "维基", "归档", "存档", "记录", "洞察", "archive", "knowledge", "Obsidian"],
        "next": "创建或更新 wiki/洞察卡模板，减少下次重复解释归档结构。",
    },
    "proactive_question": {
        "label": "可主动提问",
        "keywords": ["主动", "下次", "如果", "看到", "问我", "提醒我", "你以后", "是否", "要不要"],
        "next": "添加一条主动提问规则：只在高相似场景出现，且带冷却时间。",
    },
    "rethink": {
        "label": "可停止/重想",
        "keywords": ["不值得", "方向", "停止", "删除", "低价值", "太重", "噪音", "别", "不要", "rethink", "stop"],
        "next": "提出一次方向校准问题：这件事是该自动化、委托，还是直接停止？",
    },
}

CJK_RE = re.compile(r"[一-鿿]{2,}")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{2,}")


def event_text(ev: Event) -> str:
    return f"{ev.title} {ev.text}".strip()


def detect_categories(text: str) -> list[str]:
    t = text.lower()
    cats = []
    for cat, rule in CATEGORY_RULES.items():
        for kw in rule["keywords"]:  # type: ignore[index]
            if str(kw).lower() in t:
                cats.append(cat)
                break
    return cats


def extract_terms(text: str, max_terms: int = 5) -> list[str]:
    words = [w.lower() for w in WORD_RE.findall(text)]
    cjk = CJK_RE.findall(text)
    # Drop generic Chinese glue terms while keeping product/task words.
    stop = {"这个", "那个", "然后", "就是", "可以", "一个", "用户", "帮我", "软件", "系统", "任务", "今天", "现在"}
    terms = [w for w in words if w not in {"the", "and", "for", "with", "this", "that", "you", "agent", "hermes"}]
    terms += [x for x in cjk if x not in stop and len(x) <= 12]
    counts = Counter(terms)
    return [t for t, _ in counts.most_common(max_terms)]


def risk_for_category(cat: str) -> str:
    return {
        "cron": "medium",
        "skill": "low",
        "workflow": "medium",
        "wiki": "low",
        "proactive_question": "low",
        "rethink": "low",
    }.get(cat, "medium")


def burden_for_category(cat: str) -> str:
    return {
        "cron": "low after approval",
        "skill": "low",
        "workflow": "medium",
        "wiki": "low",
        "proactive_question": "very low",
        "rethink": "low",
    }.get(cat, "medium")


def leverage_for(score: float, cat: str) -> str:
    if score >= 75:
        return "high"
    if score >= 55:
        return "medium"
    if cat in {"skill", "cron"}:
        return "medium"
    return "low-to-medium"


def analyze_events(events: list[Event], max_suggestions: int = 3, min_score: float = 40) -> list[Opportunity]:
    buckets: dict[str, list[Event]] = defaultdict(list)
    terms_by_bucket: dict[str, Counter] = defaultdict(Counter)

    for ev in events:
        text = event_text(ev)
        cats = detect_categories(text)
        terms = extract_terms(text)
        primary_term = terms[0] if terms else "general"
        for cat in cats:
            # Category-level bucket prevents sparse data from hiding useful repeated patterns.
            key = f"{cat}:{primary_term}"
            buckets[key].append(ev)
            for term in terms:
                terms_by_bucket[key][term] += 1
            # Also maintain broad category bucket for repeated intent with varied terms.
            broad = f"{cat}:__broad__"
            buckets[broad].append(ev)
            for term in terms:
                terms_by_bucket[broad][term] += 1

    opportunities: list[Opportunity] = []
    seen_titles: set[str] = set()
    for key, evs in buckets.items():
        if not evs:
            continue
        cat = key.split(":", 1)[0]
        repeat_count = len(evs)
        unique_titles = len({e.title for e in evs if e.title})
        term_bonus = min(15, len(terms_by_bucket[key]) * 2)
        repeat_bonus = min(45, max(0, repeat_count - 1) * 18)
        base = 35
        if repeat_count >= 2:
            base += 10
        if unique_titles >= 2:
            base += 8
        if cat in {"skill", "cron", "wiki"}:
            base += 5
        score = min(100.0, base + repeat_bonus + term_bonus)
        if score < min_score:
            continue

        label = str(CATEGORY_RULES[cat]["label"])
        top_terms = [t for t, _ in terms_by_bucket[key].most_common(3)]
        phrase = " / ".join(top_terms) if top_terms else "近期对话"
        title = f"{label}：{phrase}"
        if title in seen_titles:
            continue
        seen_titles.add(title)
        evidence = [Evidence(
            event_id=e.id,
            title=e.title or e.kind,
            snippet=redact_text(e.text or e.title, 160),
            timestamp=e.timestamp,
            source=e.source,
        ) for e in evs[:4]]
        summary = f"在 {repeat_count} 条 Agent 交互中发现与“{phrase}”相关的 {label} 机会。"
        rationale = [
            f"重复证据数：{repeat_count}",
            f"相关关键词：{', '.join(top_terms) if top_terms else '无'}",
            "v0 只生成建议，不自动执行外部动作。",
        ]
        opportunities.append(Opportunity(
            id=stable_id(cat, title, str(repeat_count)),
            category=cat,
            title=title,
            summary=summary,
            score=score,
            risk=risk_for_category(cat),
            user_burden=burden_for_category(cat),
            estimated_leverage=leverage_for(score, cat),
            next_action=str(CATEGORY_RULES[cat]["next"]),
            evidence=evidence,
            rationale=rationale,
        ))

    opportunities.sort(key=lambda o: o.score, reverse=True)
    return opportunities[:max_suggestions]
