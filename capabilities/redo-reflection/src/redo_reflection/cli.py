from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

from .adapters import collect_hermes_events, collect_openclaw_events, load_jsonl
from .analyzer import analyze_events
from .config import load_simple_config, DEFAULT_CONFIG
from .io import write_events_jsonl, write_json
from .report import render_markdown


def collect_events(args, cfg: dict):
    source = args.source or cfg.get("source", "hermes")
    max_chars = int(args.max_snippet_chars or cfg.get("max_snippet_chars", 180))
    if source == "jsonl":
        if not args.input:
            raise SystemExit("--input is required for source=jsonl")
        return load_jsonl(args.input)
    if source == "hermes":
        return collect_hermes_events(profile=args.profile or cfg.get("profile", "default"), days=int(args.days or cfg.get("days", 1)), export_path=args.input, max_chars=max_chars)
    if source == "openclaw":
        return collect_openclaw_events(root=args.input, days=int(args.days or cfg.get("days", 1)), max_chars=max_chars)
    raise SystemExit(f"Unknown source: {source}")


def cmd_init_config(args):
    src = Path(__file__).resolve().parents[2] / "config.example.yaml"
    dest = Path(args.output or "redo-reflection.yaml")
    if src.exists():
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    else:
        dest.write_text("\n".join(f"{k}: {v}" for k, v in DEFAULT_CONFIG.items()), encoding="utf-8")
    print(dest)


def cmd_collect(args):
    cfg = load_simple_config(args.config)
    events = collect_events(args, cfg)
    out = Path(args.output or "events.jsonl")
    write_events_jsonl(events, out)
    print(f"wrote {len(events)} events -> {out}")


def cmd_analyze(args):
    cfg = load_simple_config(args.config)
    events = collect_events(args, cfg)
    ops = analyze_events(events, max_suggestions=int(args.max_suggestions or cfg.get("max_suggestions", 3)), min_score=float(args.min_score or cfg.get("min_score", 40)))
    if args.format == "json":
        print(json.dumps([o.to_dict() for o in ops], ensure_ascii=False, indent=2))
    else:
        print(render_markdown(ops))


def cmd_run(args):
    cfg = load_simple_config(args.config)
    events = collect_events(args, cfg)
    ops = analyze_events(events, max_suggestions=int(args.max_suggestions or cfg.get("max_suggestions", 3)), min_score=float(args.min_score or cfg.get("min_score", 40)))
    outdir = Path(args.output_dir or cfg.get("output_dir", "outputs"))
    outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    events_path = write_events_jsonl(events, outdir / f"events-{stamp}.jsonl")
    json_path = write_json([o.to_dict() for o in ops], outdir / f"opportunities-{stamp}.json")
    md_path = outdir / f"report-{stamp}.md"
    md_path.write_text(render_markdown(ops), encoding="utf-8")
    print(f"events: {events_path}")
    print(f"json:   {json_path}")
    print(f"report: {md_path}")


def cmd_install_hermes_skill(args):
    repo = Path(__file__).resolve().parents[2]
    src = repo / "skills" / "redo-reflection" / "SKILL.md"
    profile = args.profile or "default"
    home = Path.home()
    # Hermes gateway may sandbox HOME. Prefer the real user path when present.
    dest = home / ".hermes" / "profiles" / profile / "skills" / "redo-reflection" / "SKILL.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = src.read_text(encoding="utf-8").replace("__REPO_PATH__", str(repo))
    dest.write_text(text, encoding="utf-8")
    print(dest)


def build_parser():
    p = argparse.ArgumentParser(prog="redo-reflect", description="Mine Agent conversations for automation opportunities.")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--config")
        sp.add_argument("--source", choices=["hermes", "openclaw", "jsonl"])
        sp.add_argument("--profile", default=None)
        sp.add_argument("--days", type=int, default=None)
        sp.add_argument("--input", help="JSONL path, Hermes export path, or OpenClaw root depending on source")
        sp.add_argument("--max-snippet-chars", type=int, default=None)

    sp = sub.add_parser("init-config")
    sp.add_argument("--output")
    sp.set_defaults(func=cmd_init_config)

    sp = sub.add_parser("collect")
    common(sp)
    sp.add_argument("--output", default="events.jsonl")
    sp.set_defaults(func=cmd_collect)

    sp = sub.add_parser("analyze")
    common(sp)
    sp.add_argument("--max-suggestions", type=int, default=None)
    sp.add_argument("--min-score", type=float, default=None)
    sp.add_argument("--format", choices=["markdown", "json"], default="markdown")
    sp.set_defaults(func=cmd_analyze)

    sp = sub.add_parser("run")
    common(sp)
    sp.add_argument("--max-suggestions", type=int, default=None)
    sp.add_argument("--min-score", type=float, default=None)
    sp.add_argument("--output-dir", default=None)
    sp.set_defaults(func=cmd_run)

    sp = sub.add_parser("install-hermes-skill")
    sp.add_argument("--profile", default="default")
    sp.set_defaults(func=cmd_install_hermes_skill)
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)

if __name__ == "__main__":
    main()
