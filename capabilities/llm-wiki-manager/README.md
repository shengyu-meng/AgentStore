# LLM Wiki Manager

A reusable Agent OS capability for maintaining a persistent, interlinked Markdown knowledge base.

**Inspired by Karpathy's LLM-Wiki pattern.** This package does not claim ownership of the base idea; it packages a generic, privacy-safe agent workflow for turning sources and conversations into a compounding wiki.

## What it does

LLM Wiki Manager helps an agent maintain a durable knowledge base with three layers:

1. **Sources** — immutable raw inputs: articles, notes, transcripts, papers, links, files.
2. **Wiki pages** — synthesized Markdown pages with `[[wikilinks]]`, source citations, contradictions, and related pages.
3. **Operation log** — an append-only record of ingests, queries, lint checks, and maintenance actions.

The point is not RAG. RAG repeatedly re-derives answers from raw documents. A maintained wiki compiles knowledge once, then updates it as new sources arrive.

## Why this belongs in AgentStore

Most agents remember poorly: they either keep raw chat logs or forget everything. This capability gives an agent a small “knowledge filesystem”:

- source preservation
- synthesis pages
- cross-links
- contradiction tracking
- index maintenance
- query logging
- health checks

It turns memory from a pile into an operating surface.

## Default structure

```text
<wiki_root>/
  sources/              # raw sources; read-only for the agent
  wiki/
    index.md            # map of pages
    log.md              # append-only operation log
    <slug>.md           # topic/entity/concept/source pages
```

The default root is `~/wiki`, but users can set a custom root with `.agent-wiki.json`:

```json
{ "wikiRoot": "/path/to/wiki" }
```

## Page template

```markdown
# Page Title

> One-line summary.

## Overview

Main synthesis.

## Key facts / claims

- Claim with citation: (→ [[source-page]])

## Related

- [[related-page]] — why it matters

## Counter-arguments & data gaps

- Known uncertainty, disagreement, missing evidence.

## Sources

- [Source Title](../sources/example.md) — YYYY-MM-DD
```

## Operations

### Init

Create the wiki structure and starter files.

### Ingest

When given a source:

1. Read the source.
2. Identify entities, concepts, claims, contradictions, and related existing pages.
3. Create or update relevant wiki pages.
4. Update `index.md`.
5. Append to `log.md`.
6. Summarize what changed.

### Query

When asked a question:

1. Read `wiki/index.md` first.
2. Read the most relevant pages.
3. Answer with inline wiki citations such as `(→ [[page-name]])`.
4. Append a query record to `log.md`.
5. Offer to save a durable answer page if the answer is reusable.

### Lint

Check wiki health:

- orphan pages
- index gaps
- missing cross-links
- stale claims
- contradictions
- source pages without synthesized wiki pages

Ask before bulk changes.

## Safety boundaries

- Do not upload private sources or generated wiki pages to public repos.
- Do not overwrite raw sources.
- Do not silently resolve contradictions; flag them.
- Do not expose private local paths, chat IDs, credentials, account names, or personal memory.
- Use fake examples in public docs.
- Treat the user's wiki as private by default.

## Installation as a skill

Copy `skills/llm-wiki-manager/SKILL.md` into your agent skill directory, or adapt it to your runtime's capability format.

## Included files

- `skills/llm-wiki-manager/SKILL.md` — portable agent skill instructions.
- `templates/page.md` — page template.
- `templates/index.md` — index template.
- `templates/log.md` — log template.
- `examples/sample-source.md` — fake source used to test ingest behavior.

## Attribution

Inspired by Karpathy's LLM-Wiki pattern: maintain a living wiki that compounds knowledge over time rather than repeatedly re-reading raw documents.
