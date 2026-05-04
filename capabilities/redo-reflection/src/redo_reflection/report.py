from __future__ import annotations

from datetime import datetime
from .models import Opportunity


def render_markdown(opportunities: list[Opportunity], title: str = "Redo Reflection Report") -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"# {title}", "", f"> Generated: {now}", "", "v0 policy: proposal-only. No external action has been executed.", ""]
    if not opportunities:
        lines += ["## No high-confidence opportunities", "", "No repeated or high-signal automation opportunities were found in the current input window.", ""]
        return "\n".join(lines)
    lines.append("## Top opportunities")
    lines.append("")
    for i, op in enumerate(opportunities, 1):
        lines += [
            f"### {i}. {op.title}",
            "",
            f"- Category: `{op.category}`",
            f"- Score: **{op.score:.1f}/100**",
            f"- Risk: {op.risk}",
            f"- User burden: {op.user_burden}",
            f"- Estimated leverage: {op.estimated_leverage}",
            f"- Summary: {op.summary}",
            f"- Suggested next action: {op.next_action}",
            "",
            "Evidence:",
        ]
        for ev in op.evidence:
            title = ev.title or ev.event_id
            lines.append(f"- `{ev.source}` {ev.timestamp} — **{title}**: {ev.snippet}")
        if op.rationale:
            lines += ["", "Rationale:"]
            for r in op.rationale:
                lines.append(f"- {r}")
        lines.append("")
    return "\n".join(lines)
