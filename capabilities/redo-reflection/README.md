# Redo Reflection

Redo Reflection is a lightweight, proposal-only reflection layer for Agent systems.

It mines Agent conversations and action logs for automation opportunities: tasks that should become cron jobs, skills, workflows, wiki/archive templates, proactive questions, or things worth stopping.

The first adapter targets Hermes Agent, but the core is intentionally generic: any system can feed normalized JSONL events.

## Why

Full desktop Redo is heavy: screen observation, local vision, privacy, permissions, and high runtime load. This project starts from a thinner, higher-signal layer: the conversations where users already ask an Agent to do work.

> Desktop Redo decompiles screen behavior. Redo Reflection first decompiles agent-intent traces.

## Safety model

v0 is proposal-only:

- It does **not** create cron jobs automatically.
- It does **not** send messages automatically.
- It does **not** modify Hermes/OpenClaw config automatically.
- It redacts common secrets and truncates evidence snippets.
- It should never commit raw private transcripts to git.

## Install

```bash
cd capabilities/redo-reflection
python3 -m pip install -e '.[dev]'
redo-reflect --help
```

If editable install is not available, run with `PYTHONPATH`:

```bash
PYTHONPATH=src python3 -m redo_reflection.cli --help
```

## Quick start: Hermes

```bash
PYTHONPATH=src python3 -m redo_reflection.cli run \
  --source hermes \
  --profile default \
  --days 1 \
  --output-dir outputs
```

This writes:

- `events-*.jsonl` — normalized redacted event previews
- `opportunities-*.json` — structured opportunity cards
- `report-*.md` — human-readable report

## Generic JSONL input

```jsonl
{"id":"1","source":"demo","timestamp":"2026-05-04T08:00:00Z","kind":"message","title":"Daily briefing","text":"Summarize AI news every morning and archive it to the wiki","actor":"user"}
{"id":"2","source":"demo","timestamp":"2026-05-04T09:00:00Z","kind":"message","title":"Archive workflow","text":"Turn this idea into a wiki page and insight card","actor":"user"}
```

Run:

```bash
PYTHONPATH=src python3 -m redo_reflection.cli analyze --source jsonl --input sample.jsonl
```

## OpenClaw / other agents

For OpenClaw-like systems, pass a root directory:

```bash
PYTHONPATH=src python3 -m redo_reflection.cli run \
  --source openclaw \
  --input /path/to/openclaw/workspace \
  --output-dir outputs
```

For other agents, emit the normalized JSONL schema and use `--source jsonl`.

## Hermes embedding

Install the Hermes skill:

```bash
PYTHONPATH=src python3 -m redo_reflection.cli install-hermes-skill --profile default
```

Then see:

- `skills/redo-reflection/SKILL.md`
- `scripts/run_hermes_reflection.sh`
- `docs/hermes-cron.md`

## Opportunity categories

- `cron` — repeated or scheduled tasks
- `skill` — reusable procedures worth becoming a skill
- `workflow` — scripts / pipelines / automations
- `wiki` — repeated archive/wiki patterns
- `proactive_question` — moments where the Agent should ask first next time
- `rethink` — low-value repeated work worth stopping or reframing

## Development

```bash
PYTHONPATH=src python3 -m pytest -q
```
