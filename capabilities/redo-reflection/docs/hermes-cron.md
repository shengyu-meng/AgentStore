# Hermes Cron Integration

Redo Reflection can run as a daily or weekly proposal generator for Hermes.

## Recommended v0 behavior

Run once per day or once per week and deliver a short report. The report should contain at most three suggestions and should not execute them.

Example shell command:

```bash
/path/to/redo-reflection/scripts/run_hermes_reflection.sh
```

Example Hermes cron prompt:

```text
Run /path/to/redo-reflection/scripts/run_hermes_reflection.sh. Read the newest report path printed by the script. Summarize the top 1-3 Redo Reflection opportunities. Do not create cron jobs, skills, messages, or config changes unless the user explicitly confirms.
```

Suggested schedule: daily morning review or weekly review.

## Why not auto-execute?

Because the first product risk is noise and overreach. Redo Reflection v0 is a proposal layer. User confirmation is required before creating any external side effect.
