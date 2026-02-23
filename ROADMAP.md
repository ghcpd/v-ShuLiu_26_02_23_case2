# TeamWiki Roadmap

**Last Updated:** February 23, 2026  
**Status:** Living document—expect revisions as we learn

---

## Background & Context

TeamWiki has grown organically from a simple script to a daily-use tool for ~15 team members. This roadmap addresses our current inflection point: we've proven the value, but security issues and technical debt now block broader adoption and create operational risk.

**Key observation from the codebase:** We have multiple well-documented issues with clear value (#3, #5, #7, #8, #10, #12), but limited contributor time means we need careful sequencing and parallelization to avoid blocking each other or shipping half-finished work.

**What this roadmap optimizes for:**
- Security and reliability first (blocks org-wide rollout)
- High-value, low-effort wins where possible
- Clear work streams that minimize merge conflicts
- Pragmatic decisions over perfect architecture

**What this roadmap defers:**
- Major architectural changes (microservices, etc.)
- Features that don't address current pain points
- Premature optimization

This is a plan, not a commitment. We'll revisit quarterly and adjust based on what we learn.

---

## Phase 1: Stabilize & Secure (Priority: CRITICAL)

**Timeline:** 4-6 weeks  
**Goal:** Make TeamWiki production-ready and safe to expand beyond the core team

Phase 1 addresses security vulnerabilities and operational fragility that currently block broader adoption. These issues pose real risk (the January disk-full incident, hardcoded credentials in production, no authorization on delete endpoints) and prevent us from sharing TeamWiki with the wider organization.

### Work Streams (Parallelizable)

#### 1.1 Authentication & Authorization Hardening
**Owner:** @jchen (started auth system)  
**Issues:** #8  
**Scope:**
- Replace hardcoded salt with per-user random salts
- Implement proper session/token management (Flask-Login or JWT)
- Add authorization checks to all article endpoints (check user role before allowing edit/delete)
- Document authentication flow in code comments

**Why now:** Anyone can currently delete any article. This blocks org-wide deployment.

**Success criteria:**
- All endpoints enforce authentication
- Role-based permissions work (viewers can read, editors can write, admins can delete)
- Security review by at least one other contributor

---

#### 1.2 Production Configuration & Security
**Owner:** @kai (manages deployment)  
**Issues:** Deployment notes findings  
**Scope:**
- Remove `debug=True` from production
- Generate and deploy proper `TEAMWIKI_SECRET` in production
- Move all configuration to environment variables (deprecate direct `os.environ` calls in code)
- Document production config in `docs/deployment_notes.md`

**Why now:** Debug mode + default secret key = security vulnerability.

**Success criteria:**
- Production runs with `debug=False`
- Unique secret key in production environment
- All config sourced from `config.py` (no scattered `os.environ` calls)

---

#### 1.3 Basic CI/CD Pipeline
**Owner:** @maria (volunteers often)  
**Issues:** #10  
**Scope:**
- GitHub Actions workflow that runs tests on every PR
- Automated deploy script (replaces manual SSH + git pull + restart)
- Add staging environment (can be simple: same VM, different port)
- Document deployment process

**Why now:** Manual deployments are error-prone and slow down iteration.

**Success criteria:**
- Tests run automatically on PR
- One-command deploy to staging
- Deploy to production requires manual trigger but is scripted
- Rollback procedure documented

---

#### 1.4 Operational Reliability
**Owner:** @kai  
**Issues:** Deployment notes findings  
**Scope:**
- Set up log rotation (prevent disk-full recurrence)
- Add basic health check monitoring (can start simple: cron + curl + alert)
- Test backup restore procedure (document results)
- Document restart procedure and troubleshooting

**Why now:** We've had one disk-full incident; monitoring prevents recurrence.

**Success criteria:**
- Logs rotate automatically
- Health check alerts someone if app is down
- Backup restore tested and documented
- 15-minute restore time from backup (documented procedure)

---

### Collaboration Strategy for Phase 1

**Why these can run in parallel:** Each work stream touches different files with minimal overlap:
- 1.1 (auth): `app/api/*.py`, `app/db.py` (user queries)
- 1.2 (config): `config.py`, `app/main.py`, deployment files
- 1.3 (CI/CD): `.github/workflows/`, deploy scripts, README
- 1.4 (ops): Infrastructure, docs

**Coordination approach:**
- Each owner creates a feature branch
- Daily async updates in Slack (what's done, blockers)
- Quick PR reviews (target <24hr turnaround for Phase 1)
- Integration testing in staging before production deploy

**What could go wrong:**
- Auth changes might conflict with API endpoint changes → @jchen announces breaking changes early
- Config refactor might affect deployment scripts → @kai and @maria sync mid-phase
- If we fall behind, we drop 1.3 or 1.4 to next phase rather than delay auth fixes

---

## Phase 2: Quality & Developer Experience (Priority: HIGH)

**Timeline:** 6-8 weeks  
**Goal:** Address technical debt and improve search, making the codebase easier to maintain and extend

Phase 2 builds on the stable, secure foundation from Phase 1. These improvements don't block deployment but make future work much easier and address known pain points (slow search, fragile markdown rendering, low test coverage).

### Work Streams (Parallelizable)

#### 2.1 Replace Custom Markdown Parser
**Owner:** @maria  
**Issues:** #5  
**Scope:**
- Evaluate `mistune` vs `markdown` library (lightweight decision)
- Replace `app/utils/markdown_parser.py` with chosen library
- Add tests for rendering edge cases (tables, footnotes, code blocks)
- Verify all existing articles render correctly

**Why now:** Quick win (low-effort, high-value). Custom parser limits what users can write.

**Success criteria:**
- Tables, footnotes, and other markdown features work
- All existing articles render unchanged
- Test coverage for markdown rendering

---

#### 2.2 Improve Search
**Owner:** @kai  
**Issues:** #7  
**Scope:**
- **Decision:** Implement SQLite FTS5 (defer Elasticsearch)
  - Rationale: We're at ~15 users, likely <500 articles. FTS5 is good for thousands of documents, no new infrastructure.
  - Revisit Elasticsearch if we hit >2000 articles or need advanced features
- Migrate articles table to use FTS5 virtual table for content
- Add result ranking by relevance
- Benchmark search performance

**Why now:** Current LIKE-based search is slow and doesn't rank results.

**What makes this Phase 2, not Phase 1:** Search works today, just not well. Security fixes can't wait; search can.

**Success criteria:**
- Search returns ranked results (most relevant first)
- Performance tested with realistic data (500+ articles seeded)
- Fallback to LIKE search if FTS5 unavailable (for development environments)

---

#### 2.3 Normalize Tags Schema
**Owner:** TBD (good task for new contributor)  
**Issues:** #3  
**Scope:**
- Create `tags` table (id, name, slug)
- Create `article_tags` junction table
- Write migration script (parse existing comma-separated tags)
- Update API endpoints to use new schema
- Add "list all tags" and "articles by tag" endpoints

**Why now:** Unlocks better article organization and filtering.

**Success criteria:**
- Tags stored in normalized schema
- All existing tags preserved in migration
- New endpoints: `GET /api/tags` and `GET /api/tags/<tag_name>/articles`

---

#### 2.4 Improve Test Coverage
**Owner:** @maria or @jchen  
**Issues:** Testing gaps identified in `tests/`  
**Scope:**
- Set up proper test database fixtures (in-memory SQLite for fast tests)
- Add tests for article CRUD operations
- Add tests for user registration and login
- Add tests for search
- Target 60%+ coverage for core services

**Why now:** Low test coverage makes refactoring risky. We need this before adding versioning (Phase 3).

**Success criteria:**
- All tests run without requiring production database
- Core services covered (articles, users, search)
- Tests run in CI (builds on 1.3)
- Coverage report available

---

### Collaboration Strategy for Phase 2

**Sequencing:** Phase 2 starts only after Phase 1 completion (specifically 1.1 and 1.2; can overlap with 1.3/1.4 if needed).

**Why these can run in parallel:**
- 2.1 (markdown): `app/utils/markdown_parser.py`, `requirements.txt`
- 2.2 (search): `app/api/search.py`, `app/db.py` (article queries)
- 2.3 (tags): `app/models.py`, `app/db.py` (tags tables), `app/api/articles.py`
- 2.4 (tests): `tests/` directory, test fixtures

**Potential conflicts:**
- 2.2 and 2.3 both modify `app/db.py` → whoever finishes first merges; second rebases
- 2.4 needs stable APIs → starts mid-phase, after 2.1/2.2 are merged

**Coordination approach:**
- Kick off 2.1 and 2.2 first (least dependent)
- Start 2.3 one week later
- Start 2.4 when at least two of 2.1/2.2/2.3 are merged
- Continue daily async Slack updates
- Weekly 15-minute sync call to surface blockers

---

## Phase 3: Growth & Features (Priority: MEDIUM)

**Timeline:** 8-12 weeks  
**Goal:** Add high-value features that expand TeamWiki's capabilities

Phase 3 assumes completion of Phases 1 and 2: we have a secure, well-tested foundation. Now we can add features users have requested without accumulating more technical debt.

### Work Streams

#### 3.1 Article Version History
**Owner:** @alex (started branch, currently stalled)  
**Issues:** #12  
**Scope:**
- Create `article_versions` table (article_id, version_number, title, content, author, timestamp)
- Store version on every update
- Add API endpoints: `GET /api/articles/<id>/history` and `GET /api/articles/<id>/versions/<version>`
- Add UI to view article history (if frontend exists; else, API-only)
- Implement "restore to version X" functionality

**Why Phase 3:** Requires stable auth (Phase 1) and good tests (Phase 2) to implement safely.

**Success criteria:**
- Every article edit creates a version
- Users can view version history
- Users can restore previous versions
- Storage impact documented (plan for cleanup/archival if needed)

---

#### 3.2 Simple Frontend UI
**Owner:** TBD  
**Issues:** Informal discussion notes  
**Scope:**
- **Decision needed:** Framework choice (React? Vue? Plain HTML+JS?)
  - Recommendation: Start with plain HTML + vanilla JS (avoid build complexity)
  - Reassess if we need richer interactions
- Create basic UI for:
  - Browse articles (list view)
  - Read article (single article view with rendered markdown)
  - Search interface
  - Login/logout
- Serve UI from Flask (add templates/ and static/ directories)
- Keep API-first design (UI consumes same API external users would)

**Why Phase 3:** Not blocking current users (API works). Prioritize security and reliability first.

**Success criteria:**
- Non-technical users can browse and read articles without API calls
- Search works from UI
- UI respects user authentication

---

#### 3.3 Database Migration to PostgreSQL (CONDITIONAL)
**Owner:** @kai  
**Issues:** Comment in `app/db.py`  
**Scope:**
- Only if we decide to expand beyond ~50 users or need specific PostgreSQL features
- Create migration script (SQLite → PostgreSQL)
- Update `app/db.py` to support both SQLite and PostgreSQL (via environment variable)
- Test in staging
- Document rollback procedure

**Why conditional:** SQLite works fine for current scale. Don't migrate prematurely.

**Trigger criteria for this work:**
- Active user count >50, or
- Need for features requiring PostgreSQL (full-text search in multiple languages, advanced replication), or
- SQLite performance degrades

**Success criteria:**
- Zero-downtime migration
- All data preserved
- Rollback tested

---

### Collaboration Strategy for Phase 3

**Sequencing:** Phase 3 starts only after Phase 1 completion and most of Phase 2 (at minimum: 2.4 test coverage).

**Dependencies:**
- 3.1 (versioning) depends on tests (2.4) and auth (1.1)
- 3.2 (frontend) depends on auth (1.1) and quality APIs
- 3.3 (PostgreSQL) is independent but low priority

**Approach:**
- Start 3.1 first (highest user demand)
- 3.2 can run in parallel (different files)
- 3.3 waits for decision trigger

---

## Key Decision Points & Uncertainties

These decisions could significantly change the roadmap. We'll revisit them at phase boundaries.

### 1. Search Strategy (Decision point: Start of Phase 2)
**Options:**
- A) SQLite FTS5 (recommended)
- B) Elasticsearch

**Current recommendation:** FTS5 (simpler, no new infrastructure, good for our scale)

**What changes the decision:**
- Article count grows >2000
- Need multi-language search
- Need advanced ranking/scoring

**Who decides:** @kai leads, team consensus

---

### 2. Database Backend (Decision point: Mid-Phase 3 or when triggered)
**Options:**
- A) Stay on SQLite (recommended for now)
- B) Migrate to PostgreSQL

**Current recommendation:** SQLite until we hit 50+ users or specific PostgreSQL features needed

**What changes the decision:**
- Performance degrades
- User count >50
- Need advanced features (replication, complex transactions)

**Who decides:** @kai leads, team consensus

---

### 3. Frontend Framework (Decision point: Start of Phase 3.2)
**Options:**
- A) Plain HTML + vanilla JS (recommended to start)
- B) React/Vue/Svelte

**Current recommendation:** Start simple, upgrade if needed

**What changes the decision:**
- Rich interactivity needed (real-time collaboration, complex UI state)
- Team has strong preference/expertise

**Who decides:** Whoever takes 3.2, with team input

---

### 4. Scope Expansion to Broader Org (Decision point: After Phase 1 completion)
**Trigger:** Security fixes complete, 2+ weeks of stable production

**What we'll evaluate:**
- Is auth system solid?
- Are backups tested?
- Do we have monitoring?
- Review security posture with infosec if available

**Who decides:** @kai and @maria lead, team consensus required

---

## Explicitly Out of Scope (Deferred Indefinitely)

These items came up in discussions but are explicitly deferred. We can revisit if context changes dramatically.

### Microservices Architecture
**Why out of scope:** Current scale (~15 users, single team) doesn't justify the complexity. Flask monolith is appropriate architecture for our needs.

**What would change this:** Growth to 100+ users, multiple independent teams maintaining different services, or specific reliability requirements that demand service isolation.

---

### PDF Export
**Why out of scope:** Mentioned as "nice to have" but no strong user demand. Low priority.

**What would change this:** Specific compliance requirement or 5+ user requests for the feature.

---

### Real-time Collaboration (Google Docs-style editing)
**Why out of scope:** Significant technical complexity (WebSockets, CRDT or OT, conflict resolution). We're an internal wiki, not a collaborative editor.

**What would change this:** User workflow analysis showing collaboration on single article is common.

---

### Multi-tenancy / SaaS Offering
**Why out of scope:** TeamWiki is purpose-built for our internal team. Making it multi-tenant would require authentication rework, data isolation, billing, etc.

**What would change this:** Explicit decision to turn this into a product for external customers.

---

### Mobile Apps
**Why out of scope:** Web UI (Phase 3.2) works on mobile browsers. Native apps are significant effort for unclear benefit.

**What would change this:** User research showing specific mobile-native features are needed (offline access, push notifications).

---

## How We'll Use This Roadmap

**This is a living document.** We'll:
- Review at the end of each phase
- Update as we learn (especially decision points)
- Revise priorities if production incidents occur
- Adjust scope if contributor availability changes

**What success looks like:**
- Phase 1 complete + stable for 2 weeks → expand to broader org
- Phase 2 complete → codebase is pleasant to work in, search is fast
- Phase 3 complete → TeamWiki has features users request, scales to 50+ users

**What failure looks like:**
- Skipping Phase 1 to work on features → security incident
- Working on all phases simultaneously → nothing ships
- Treating roadmap as contract instead of plan → missing opportunities to adapt

---

## Questions or Feedback?

This roadmap reflects our current understanding of TeamWiki's needs based on the codebase, issues, and deployment notes as of February 2026. If you have concerns, spot something we missed, or want to propose adjustments:

- Open a GitHub issue tagged `roadmap`
- Discuss in team Slack channel
- Bring it up at weekly check-ins

Contributors: @kai, @maria, @jchen, @alex, and anyone else who wants to help.
