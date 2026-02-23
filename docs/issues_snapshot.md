# Open Issues / Discussions (snapshot as of 2026-02-20)

This file is a quick snapshot of our open issues and ongoing discussions for reference. It's not always perfectly up to date — check GitHub for the latest.

---

### #3 — Tags system needs work
Opened by @maria, 2025-11-14

Tags are stored as comma-separated strings in the articles table. This works but makes it hard to do things like "list all tags" or "find all articles with tag X" efficiently. We talked about normalizing this into a separate table but haven't gotten to it.

---

### #5 — Replace custom markdown renderer with a library
Opened by @maria, 2025-12-02

Our custom markdown parser in `utils/markdown_parser.py` handles the basics but doesn't support tables, footnotes, or other features people have asked for. We should probably just adopt `mistune` or `markdown`. Low-effort, high-value.

---

### #7 — Search improvements: FTS5 vs Elasticsearch
Opened by @kai, 2026-01-10

Current search is just SQL LIKE queries, which is slow and doesn't rank results. Two options discussed:
1. SQLite FTS5 — stays simple, no new infrastructure
2. Elasticsearch — more powerful, but adds operational complexity

No decision yet. Depends partly on whether we expect the article count to stay under ~500 or grow significantly.

---

### #8 — Auth and permissions are bare minimum
Opened by @jchen, 2026-01-15

User registration and login work but:
- Password hashing uses a hardcoded salt
- No session or token management
- No permission checks on article endpoints (anyone can delete anything)
- Role field exists in DB but isn't used anywhere

This probably needs attention before we share the tool with the broader org.

---

### #10 — No CI/CD pipeline
Opened by @kai, 2026-02-01

We deploy manually by SSHing into the server. There's no automated testing on PRs either. Would be nice to have at least basic CI (run tests on push) and maybe a simple deploy script.

---

### #12 — Article versioning / edit history
Opened by @maria, 2026-02-10

A few people have asked about seeing who edited an article and what changed. We don't track edit history right now. @alex started a branch for this but it's stalled.

---

### Informal notes

- @kai mentioned wanting to add an "export to PDF" feature at some point, but this is low priority.
- There's been talk about adding a simple web UI (we only have the API right now), possibly with a lightweight frontend framework.
- @jchen asked if we should split the project into separate services eventually, but the consensus was this is overkill for our current scale.
