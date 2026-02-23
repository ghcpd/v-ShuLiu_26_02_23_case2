# TeamWiki Roadmap

> _Living plan for maintaining and evolving the service. Fundamental assumptions, phases, and how we work.

---

## Background

TeamWiki began as a throw‑away script to serve Markdown files. Over the last two years it has become a lightweight internal knowledge base used daily by ~15 people. The codebase has been shaped by whoever had urgent needs at the moment, resulting in a mix of quick hacks, TODO comments, and partially‑implemented features. We now have:

- a Flask API with article, user and search endpoints
- SQLite storage (with notes about PostgreSQL)
- a custom Markdown renderer, crude auth, and CSV tags
- an issues snapshot capturing open debates (#3, #5, #7, #8, #10, #12, etc.)
- virtually no automated tests or CI/CD

With the team’s bandwidth limited and our user base slowly expanding, we risk burn‑out, duplicated work, and degraded quality unless we adopt some structure. This roadmap exists to:

1. Clarify what we want to achieve in the next 6–12 months.
2. Enable 3–5 contributors to make progress in parallel without blocking each other.
3. Highlight key decisions that could change the plan.
4. Document what we deliberately defer (and why).


## Phases

### Phase 1 – “Stabilise & secure” (0–3 months)

**Goals**

1. Replace the crude auth/login with a minimal, tested system using a library (e.g. Flask‑Login or JWT). enforce role‑based permissions on article endpoints.
2. Add basic CI:
   - run existing tests on each push
   - add a `requirements-dev.txt` and a `tox`/`pytest` invocation
3. Improve test coverage to include create/update/delete for articles, search, and user flows. Introduce a test database fixture.
4. Land a small deploy script (`deploy.sh` or GitHub Action) that runs migrations and restarts the service.
5. Tackle low‑hanging debt:
   - swap the hand‑rolled Markdown parser for `mistune` or `markdown` (#5)
   - add a `tags` table or at least helper functions to list tags (#3) – schema migration only, keep existing CSV data for now.

**Why first?**  Security and confidence are prerequisites for opening TeamWiki to a broader audience and for other work to build on. Most Phase 1 tasks can be done independently: one person on auth, another on tests/CI, another on schema/markdown.

### Phase 2 – “Scale & polish” (3–8 months)

**Goals**

1. Decide and implement search strategy (#7): prototype SQLite FTS5; if it proves insufficient, evaluate Elasticsearch but keep it optional.
2. Design and begin migrating to PostgreSQL (or at least make the DB layer pluggable).
3. Implement article versioning/edit history (#12) – schema change, service layer, and a simple UI or API endpoints.
4. Formalise configuration (central `config.py`, environment‑aware settings) and remove remaining direct `os.environ` uses.
5. Start work on a basic web UI (could be a static React/Vue page hitting the API) as an opt‑in experiment; keep it decoupled from the API so backend work can continue.

**Coordination**\n
- Search/DB migration is one stream – whoever owns the FTS5/ES decision should also help with schema changes.
- Versioning and UI can be parallel: the API work for history doesn’t depend on the UI’s design; the UI can initially use stub data.
- Core maintainers should keep a shared Kanban board (GitHub Projects or similar) to avoid stepping on each other’s branches.

### Phase 3 – “Prepare for growth” (8–12 months)

**Goals**

1. Evaluate metrics: set up basic logging/usage tracking to confirm scaling needs.
2. Harden deployment: add staging environment, rollbacks, and database migrations with `alembic` or similar.
3. Optional improvements (budget permitting): PDF export, mobile‑friendly UI tweaks, polishing performance bottlenecks.
4. Revisit architecture discussion (#? from docs) – if traffic or feature complexity warrants, draft a split‑service plan or cloud migration.

This phase may extend beyond 12 months depending on resource availability; it’s intentionally loose, focused on making the project sustainable rather than adding features.


## Collaboration Strategy

- **Parallel tracks.** Divide work into roughly independent tracks: authentication/permissions, data/search, testing/CI, UI/UX/schema clean‑up. Each contributor can pick one track per sprint (~2–4 weeks).
- **Feature branches with living docs.** Open a branch per significant change and update `ROADMAP.md` or add a note in `docs/` when decisions are made. This keeps the plan current and surfacing conflicts early.
- **Weekly syncs (15 minutes).** A short stand‑up in chat to note who’s working on what and flag blockers.
- **Code ownership rotation.** Rotate who reviews which areas so knowledge doesn’t silo. Use GitHub labels (`auth`, `search`, `db`, `ci`) to tag PRs.
- **Issue refinement sessions.** Once per month, pick 2–3 open issues from `issues_snapshot.md`, move them to GitHub with the relevant phase tag, and break them into smaller tasks if necessary.

This approach ensures 3–5 people with limited availability can work concurrently without merge conflicts or wasted effort.


## Key Uncertainties & Decision Points

1. **Search backend** – SQLite FTS5 vs Elasticsearch (or other) will influence schema, infra, and operations. Prototype early in Phase 2 and record results in `docs/decision_search.md`.
2. **Database choice** – if we commit to PostgreSQL, schema migrations and dependency management change. The PostgreSQL migration could be postponed if SQLite serves for another year.
3. **Auth library** – choice of Flask‑Login vs JWT vs custom token. The remaining endpoints must be adjusted accordingly. Keep it pluggable so the decision can be revisited.
4. **How far to normalise tags** – full many‑to‑many table vs lightweight helper functions. A minimal schema change in Phase 1 lets us defer full tag features.
5. **Web UI scope** – we don’t want the UI to become its own monster; decide early if we’re building just a thin client or a richer single‑page app.

Whenever a decision is made, document it in the repo (`docs/` or `roadmap` section) so future contributors understand the context.


## Out‑of‑Scope / Deferred Items

- **PDF export** – mentioned in notes but low value; revisit after core improvements.
- **Splitting into micro‑services** – the “separate services” discussion is overkill unless we hit high load; the monolith is fine for now.
- **Full frontend rewrite** – we will start with a minimal UI in Phase 2, but a complete rewrite (e.g. migrating to a heavy JS framework) is deferred indefinitely.
- **Elasticsearch infrastructure** – we will prototype but not deploy ES until there’s real evidence of need.
- **Advanced analytics / usage metrics** – useful later, but priority is on stability and feature completeness.

These items are documented here so contributors don’t feel compelled to chase them prematurely.

---

*The roadmap above is not a contract but a shared intent. Update it as reality changes; the file itself is the simplest living document we have.*
