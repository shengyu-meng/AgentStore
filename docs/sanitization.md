# Sanitization Checklist

AgentStore is public. Before publishing a capability, verify that it does not include:

- API keys, tokens, passwords, cookies, session dumps
- `.env`, auth files, browser profiles, SSH keys
- raw private transcripts or user messages
- private Telegram/Discord/Slack IDs
- local absolute paths like `/Users/<name>/...`
- personal cron job IDs or private scheduler state
- generated outputs containing private evidence
- git history from a private working repository

Recommended checks:

```bash
grep -RInE '(ghp_|github_pat_|sk-[A-Za-z0-9]{20,}|api[_-]?key\s*=|token\s*=|password\s*=)' . --exclude-dir=.git || true
grep -RInE '(/Users/|\.hermes|\.openclaw|telegram:|discord:)' . --exclude-dir=.git || true
```

A public capability should include examples, not private traces.
