# TeamWiki Roadmap (Living Document)

> Updated: 2026-02-23
> Owners: rotating maintainers (@kai, @maria, @jchen, @alex + 1 more contributor)

## Background & Current State
- **Usage:** ~15 daily internal users; API-only Flask app (`app/main.py`) serving Markdown content from SQLite (`app/db.py`).
- **Strengths:** Simple architecture, easy local setup (`python app/main.py`), clear service layer (`app/services.py`), basic auth endpoints, nightly SQLite backup.
- **Known pain points (from `docs/issues_snapshot.md` & code):**
  - Tags stored as CSV strings in `articles` table (#3).
  - Custom Markdown renderer missing features (`app/utils/markdown_parser.py`, #5).
  - Search is `LIKE` queries (`app/api/search.py`) with an undecided FTS vs Elasticsearch path (#7).
  - Auth security gaps: hardcoded salt, no sessions/tokens, no RBAC enforcement on routes (#8).
  - No CI/CD or tests that reliably run (`tests/test_articles.py` skips without fixtures) (#10).
  - Deployment runs with `debug=True`, static secret, no health checks (`docs/deployment_notes.md`).
  - Versioning/edit history desired but not designed (#12).

> This roadmap is intentionally lightweight. We adjust as we learn.

---

## Phase 1 — Stabilize & Reduce Operational Risk (Weeks 1–3)
**Goals:** make current features safe to run; get minimal tests + CI; tighten auth.

**Deliverables:**
- **Config hygiene:** remove `debug=True` in prod, use `config.py` consistently, ensure `TEAMWIKI_SECRET` required in prod.
- **Auth hardening:** per-user salts + proper hashing (e.g., `werkzeug.security`), session/token strategy, enforce role checks on article mutations.
- **Minimal test harness:** add pytest fixtures for temp SQLite DB; cover `list_articles`, `create/update/delete`, auth flow; make `tests/test_articles.py` deterministic.
- **Basic CI:** GitHub Actions workflow running tests + lint (e.g., `black --check` optional), caching deps.
- **Operational fixes:** log rotation, healthcheck endpoint hooked to monitoring, verify backup restore.

**Parallel work split (3–5 contributors):**
- **Contributor A (Security):** auth hashing + role enforcement in `app/api/users.py`, `app/api/articles.py`.
- **Contributor B (Testing/CI):** fixtures, test DB (`sqlite:///tmp`), GitHub Actions YAML, coverage gating.
- **Contributor C (Config/Ops):** production config toggles, `init_db` idempotency, log rotation script, docs updates in `docs/deployment_notes.md`.
- **Contributor D (Docs):** update `README.md`, `docs/contributing.md` with new workflows.

**Milestones/Checkpoints:**
- ✅ CI green on `main` for 3 consecutive merges.
- ✅ Auth endpoints return tokens/sessions; article mutations require auth.
- ✅ `TEAMWIKI_SECRET` set in prod; `debug=False` enforced.

**Decision points / uncertainties:**
- Token strategy: Flask-Login vs JWT vs simple session cookies.
- Minimum test coverage threshold (start low, e.g., 40%).

---

## Phase 2 — Feature Completeness & Data Model Cleanup (Weeks 4–8)
**Goals:** improve authoring/search experience; clean up schema; prep for scale within SQLite.

**Deliverables:**
- **Tags normalization:** new `tags` table + join table; migration script; backfill CSV tags; update `app/services.py` and `app/api/articles.py` to accept arrays; add list-tags endpoint.
- **Markdown renderer swap:** replace custom parser with `mistune` or `markdown` (issue #5). Add tests for basic and advanced Markdown (tables, code fences, footnotes). Ensure XSS sanitization.
- **Search upgrade (Phase 2a):** implement SQLite FTS5-based search path with ranking; keep `LIKE` as fallback. Benchmarks vs current approach; abstract search interface.
- **Versioning groundwork:** design schema (e.g., `article_revisions` table with `article_id`, `content`, `editor`, `edited_at`), stub service in `app/services.py`, keep API opt-in.

**Parallel work split:**
- **Contributor A (DB/Tags):** migrations, DAO updates (`app/db.py`), transition script, tests.
- **Contributor B (Markdown):** library integration, sanitization, regression tests.
- **Contributor C (Search):** FTS5 prototype, benchmarks, API changes in `app/api/search.py` with feature flag.
- **Contributor D (Versioning design):** schema draft, service interface, non-invasive hooks on `edit_article`.

**Milestones/Checkpoints:**
- ✅ Cutover to normalized tags without breaking existing clients (provide compatibility path for `tags` CSV until sunset date).
- ✅ FTS5 search behind `SEARCH_BACKEND=fts5` env; measured latency <100ms for 500 articles.
- ✅ Renderer switch with XSS-safe output.

**Decision points / uncertainties:**
- Migration tooling: raw SQL vs Alembic (introduces dependency).
- FTS5 availability on target OS; if unavailable, revisit ES plan.
- Versioning storage: full copies vs diffs; retention policy.

---

## Phase 3 — UX & Scalability Options (Weeks 9–14, adjustable)
**Goals:** enhance usability and prepare for optional growth beyond current team.

**Deliverables:**
- **Lightweight UI:** simple frontend (could be Flask templates or a small SPA) consuming existing APIs; auth-aware actions; minimal theming.
- **PostgreSQL readiness:** abstract DB connections; enable Postgres in non-prod; performance tests; migration plan (optional rollout).
- **Monitoring/alerts:** basic uptime checks, error alerting (e.g., Sentry), and dashboard.
- **Export/backup tooling:** verify restore runbook; optional PDF export POC (if time allows).

**Parallel work split:**
- **Contributor A (Frontend):** basic UI pages (list, view, edit), auth integration.
- **Contributor B (DB abstraction):** refactor `app/db.py` into repository layer; introduce config-driven engine (SQLite default, Postgres optional).
- **Contributor C (Ops/Monitoring):** health probes, alerting, log aggregation.

**Milestones/Checkpoints:**
- ✅ UI usable for daily authoring without needing Postman/curl.
- ✅ Postgres dev environment passes full test suite.
- ✅ Monitoring alerts tested.

**Decision points / uncertainties:**
- Whether to keep API-only vs investing in UI long term.
- Operational constraints for introducing Postgres.

---

## Collaboration Strategy (Limited-Time Contributors)
- Work in **small PRs** mapped to the files/services above; keep a short-lived feature branch per contributor.
- Use **feature flags/env vars** (`SEARCH_BACKEND`, `USE_MISTUNE`, `DB_BACKEND`) to avoid blocking merges.
- Establish **weekly 30-min sync** to rebalance work; async updates in GitHub issues referencing concrete files (e.g., `app/api/search.py`).
- Add **lightweight ADRs** (Architecture Decision Records) in `docs/adr/` for hash strategy, search backend, and DB migrations.
- Keep **backlog groomed** in `docs/issues_snapshot.md` until GitHub issues are canonical again.

---

## Deferred / Out-of-Scope (for now)
- **Elasticsearch deployment**: defer until FTS5 proves insufficient (#7); avoid infra overhead.
- **Full-blown RBAC UI/admin console**: start with API enforcement; UI later if needed.
- **Microservices split**: monolith suffices today; revisit if request volume or team size grows.
- **Advanced version diffing**: start with full-content snapshots; postpone diff/merge UI.
- **PDF export and fancy integrations**: low priority; queue behind stability and search.

---

## How to Update This Roadmap
- Treat as a **living document**; update per sprint/retro.
- Each phase may overlap; aim for incremental, reversible changes.
- Add lessons learned and adjust scope based on production feedback.
