# TeamWiki Roadmap (Living Document)

> 📌 This roadmap is grounded in our current code (`app/`, `config.py`, `tests/`) and docs (`docs/issues_snapshot.md`, `docs/deployment_notes.md`). It should evolve as we learn. Target scope: small internal team (~15 users) with 3–5 part-time contributors.

## 🔎 Background & Current State
- **Architecture:** Flask app with blueprints (`app/api/*`), a thin services layer (`app/services.py`), and a SQLite backend (`app/db.py`). Config exists (`config.py`) but is not consistently used.
- **Features:** CRUD for articles, basic markdown rendering (`utils/markdown_parser.py`), simple search via SQL `LIKE`, minimal user registration/login (`api/users.py`) with roles unused.
- **Operations:** Single VM deployment (Ubuntu 22.04) with manual git pulls and `systemctl`. Prod runs with `debug=True` and default secret key (see `deployment_notes.md`). Backups exist but restores untested; logs not rotated.
- **Quality:** Tests exist (`tests/test_articles.py`) but are integration-style and skip when DB missing. No CI/CD pipeline.
- **Open Issues Snapshot:**
  - #3 tags denormalized (comma-separated string in `articles.tags`).
  - #5 markdown parser lacks features; consider `markdown`/`mistune`.
  - #7 search: SQLite FTS5 vs Elasticsearch (ES scaffolding commented in `api/search.py`).
  - #8 auth/permissions weak (static salt, no sessions/tokens, roles unused).
  - #10 no CI/CD.
  - #12 versioning/edit history (placeholder `compute_diff` in `utils/helpers.py`).

## 🧱 Phase 1 — Stabilize & Secure Foundation (Weeks 1–4)
**Goals:** Remove operational/security footguns, enable safe iteration, and align code with config.

**Deliverables:**
- ✅ Production runs with `debug=False`, real `SECRET_KEY`, and config centralized via `config.py` (wire into `app/main.py`, `app/db.py`).
- ✅ Basic CI: run `pytest`, lint (optional) on PRs; use GitHub Actions.
- ✅ Test harness: ephemeral SQLite path via `TEAMWIKI_DB_PATH` fixture; seed sample data for tests.
- ✅ Password hashing and sessions: replace static salt in `api/users.py` with `werkzeug.security` or `passlib`; issue simple session tokens (Flask session/JWT) and store per-user salt.
- ✅ Operational hygiene: log rotation (logrotate/systemd), health checks, and restore drill for backups.

**Key tasks (parallelizable):**
- *Ops/Config:* Refactor `app/main.py` and `app/db.py` to consume `config.py`; add `DEBUG_MODE`, `SECRET_KEY`, `DATABASE_PATH` wiring; add `.env` example.
- *Security/Auth:* Implement proper password hashing & session/token issuance; add minimal auth decorator; start enforcing on mutating endpoints in `api/articles.py`.
- *CI & Tests:* Create GitHub Actions workflow; refactor `tests/test_articles.py` to use temp DB (pytest fixture), add coverage for create/update/delete and search.
- *Deployment:* Update `docs/deployment_notes.md` with new steps; add simple `scripts/deploy.sh` (optional); configure log rotation and test backup restore.

## 🧩 Phase 2 — Core UX & Information Architecture (Weeks 4–8)
**Goals:** Improve content quality and discoverability while keeping infra simple.

**Deliverables:**
- ✅ **Search upgrade:** Implement SQLite **FTS5** in `app/db.py`/`app/api/search.py`. Keep ES path behind a feature flag; document decision criteria.
- ✅ **Tags normalization:** Introduce `tags` table + join table; migration script to convert comma-separated strings; adjust `app/services.py` and serializers (`Article.tags`).
- ✅ **Markdown rendering:** Replace `utils/markdown_parser.py` with `markdown` or `mistune`; add tests for tables/code blocks/links; keep a fallback or feature flag.
- ✅ **Authorization:** Use `User.role` to gate delete/update; add simple role checks in `api/articles.py`.
- ✅ **Migrations:** Add a lightweight migration tool (e.g., `alembic` or custom SQL scripts) to handle schema changes safely.

**Key tasks (parallelizable):**
- *Search stream:* Implement FTS5 virtual table and triggers; adjust `search.py`; benchmark on sample data; add tests.
- *Data model stream:* Add new tag tables and migration script; update `services.py` join/serialize; backfill existing data.
- *Rendering stream:* Swap markdown renderer; deprecate `markdown_parser.py`; add XSS-safe sanitization (e.g., `bleach`).
- *Authz stream:* Implement role checks and helper decorators; expand tests for permission paths.
- *Migration tooling:* Set up alembic (or simple versioned SQL scripts) and document process.

## 🚀 Phase 3 — Growth & Nice-to-Haves (Weeks 8+; optional/prioritized later)
**Goals:** Add value-add features and prepare for scale if/when needed.

**Candidates:**
- 🔁 **Versioning/edit history (#12):** Add `article_revisions` table; implement `compute_diff` in `utils/helpers.py`; expose history endpoints.
- 🧱 **PostgreSQL option:** Abstract DB connection and add config toggle; provide migration path from SQLite (evaluate when concurrency or size dictates).
- 🔍 **Elasticsearch integration:** Only if FTS5 proves insufficient; reuse commented scaffold in `api/search.py`.
- 🧾 **Export to PDF:** Batch export endpoint; leverage a library (e.g., `weasyprint`).
- 🖥️ **Web UI:** Lightweight frontend for CRUD/search; can be separate repo or Flask templates.
- 📊 **Monitoring:** Simple uptime and error tracking; e.g., health check endpoint already exists (`/health`).

_prioritize based on user demand and team bandwidth._

## 🤝 Collaboration Strategy (3–5 part-time contributors)
- **Workstreams:**
  1. **Ops/Deployment & CI** — config wiring, GitHub Actions, log rotation, backup restore drills.
  2. **Auth & Security** — password hashing, sessions/tokens, role enforcement.
  3. **Search & Tags** — FTS5, tag normalization, migration scripts.
  4. **Rendering & UX** — markdown library swap, sanitization, (later) UI.
  5. **Data/Migrations** — alembic setup, schema versioning support.
- **Branching & reviews:** Short-lived feature branches; PRs require CI green and at least one review.
- **Testing discipline:** Provide fixtures for temp DB; no tests touching prod `wiki.db`. Use `TEAMWIKI_DB_PATH` override in tests.
- **Feature flags:** Use simple config toggles (env vars) for experimental features (ES search, markdown renderer, Postgres) to avoid blocking others.
- **Cadence:** Weekly 30–45 min sync to unblock; async updates in GitHub issues/Slack.

## ❓ Decision Points & Uncertainties
- **Search backend:** FTS5 vs Elasticsearch — revisit after measuring article count (>500?) and search relevance needs.
- **Database choice:** Stay on SQLite vs migrate to Postgres — depends on concurrency, size, and ops comfort. Note `app/db.py` references a future Postgres plan.
- **Auth model:** Flask sessions vs JWT vs corporate SSO — determine based on org requirements. Current `api/users.py` is minimal.
- **Migration tooling:** Alembic vs lightweight custom scripts — choose based on team familiarity.
- **Versioning UX:** Full diff view vs simple snapshot history — affects schema design and UI/API.
- **UI scope:** Build-in Flask templates vs separate frontend — impacts routing and auth flows.

Capture decisions in this file (append dated notes) and in GitHub issues.

## 📴 Deferred / Out-of-Scope for Now (and Why)
- **Microservices split:** Overkill given current scale; monolith simpler to operate.
- **Elasticsearch deployment:** Adds infra complexity; defer until FTS5 limits hit.
- **SSO integration:** Valuable, but requires org coordination; defer until auth hardening done.
- **Full-featured UI framework:** Focus first on API stability and security; UI can follow.
- **PDF export:** Nice-to-have; prioritize core search/auth first.

---
> 📅 Last updated: 2026-02-23. Treat this as a living plan — adjust based on metrics, user feedback, and team bandwidth.
