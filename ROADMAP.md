# TeamWiki Roadmap

**Last Updated:** February 23, 2026  
**Status:** Living plan – review quarterly or when major decisions occur

---

## Background

TeamWiki is a lightweight internal knowledge base currently serving ~15 team members. The codebase has grown organically from a simple script into a functional Flask API with SQLite storage, basic user authentication, and full-text search.

**What's Working:**
- Core article CRUD operations are stable and in daily use
- Database schema supports the current content volume (~500 articles expected as cap)
- Modular API structure with blueprints makes adding endpoints straightforward

**What Needs Attention:**
- **Critical:** Security gaps in authentication, authorization, and production configuration that pose risk before broader adoption
- **High:** Accumulating technical debt (custom markdown parser, comma-separated tags, LIKE-based search) that will compound as usage grows
- **Medium:** Operational overhead (manual deployment, no CI/CD, no monitoring) will become unsustainable when the team scales
- **Nice-to-have:** Feature requests (versioning, PDF export, UI) are lower priority than stability

---

## Why A Roadmap Matters Now

1. **Inflection point on security:** The tool works but isn't production-hardened. As usage grows beyond the core team, security gaps become liabilities.
2. **Competing priorities with no clear decision process:** Multiple open issues (#7, #4) require strategic choices (search tech, database) that aren't being made. Roadmap forces alignment.
3. **Part-time contributor coordination:** With 3–5 contributors working on limited time, parallelization and clear separation of work prevents bottlenecks and duplicated effort.
4. **Avoiding false urgency:** Not everything is equally important. Roadmap clarifies what's deferred and why, preventing reactive firefighting.

---

## Key Risks & Opportunities

### Risks
- **Security regression:** Current hardcoded salt, lack of token management, and missing permission checks could leak team knowledge if a contributor account is compromised.
- **Scaling ceiling with SQLite:** If article count or concurrency grows significantly, an unplanned database migration will be disruptive.
- **Test coverage debt:** Low test suite means bugs slip into production; lack of CI means we discover issues after deployment.
- **Knowledge loss:** No versioning means accidental deletions or overwrites are permanent unless backups are restored.

### Opportunities
- **Improved search UX:** Simple FTS5-based ranking will feel noticeably faster; Elasticsearch is an option later if scale justifies it.
- **Tagging as a feature:** Normalizing tags opens new workflows (browsing by tag, tag-based permissions).
- **Portable content:** A proper markdown library supports export/portability that wasn't possible before.
- **Safety through versioning:** Even basic edit history prevents accidental loss and enables auditing.

---

## Phases

### Phase 1: Security & Stability Foundation (4–6 weeks)

**Goal:** Make TeamWiki safe to use as organizational knowledge base and operational foundation solid enough for a part-time team.

**Success Criteria:**
- All password hashes use per-user salt and bcrypt
- Session or JWT token system in place; login returns a token instead of plain response
- Authorization checks on all article endpoints (only author or admin can edit/delete)
- Production config hardened (secret key from environment, debug off, all modules use config.py)
- Basic test suite with database fixtures (>50% coverage)
- CI pipeline runs tests on every PR
- Health monitoring alerts on outages

**Parallel Work Streams** (assign one per contributor; dependencies marked):

1. **Auth Rewrite** (2-3w)
   - Switch to `bcrypt` or `argon2` for password hashing
   - Implement JWT token generation on login
   - Add token validation middleware to protected endpoints
   - Deprecates hardcoded salt approach
   - *Blocks:* Permission checks (stream 2)

2. **Permission System** (2-3w, can start in parallel after initial auth)
   - Add permission checks on article edit/delete endpoints
   - Respect role field (admin, editor, viewer) in database
   - Create fixtures for test users with different roles
   - *Depends on:* Stream 1 (token validation)

3. **Production Hardening** (1-2w, can run in parallel)
   - Move secret key to environment variable (not in code)
   - Set `debug=False` in production
   - Ensure all modules read from `config.py` instead of direct `os.environ`
   - Create `.env.example` for deployment reference
   - Verify production backup/restore process works

4. **Testing & CI Infrastructure** (2-3w, can run in parallel)
   - Create pytest fixtures for test database (in-memory SQLite or temp file)
   - Rewrite existing tests to use fixtures
   - Add tests for auth (register, login, invalid creds)
   - Add tests for permissions (author can edit, viewer cannot)
   - Write GitHub Actions workflow (or equivalent CI) to run tests on PR
   - Target >50% coverage of critical paths (auth, permissions, core article ops)

5. **Monitoring & Logging** (1-2w, can run in parallel)
   - Add simple health check endpoint (already exists; extend it)
   - Log all auth attempts and permission failures to file with rotation
   - Set up basic alerting on 5xx errors or health check failures
   - Document how-to-check-logs in deployment notes

**Deliverables:**
- Merged PRs for each stream with code review sign-off
- Updated `docs/deployment_notes.md` with security checklist
- Set `.env.example` in repo; update README with "how to set up before deploy"
- GitHub Actions workflow file in `.github/workflows/`
- Test report showing baseline coverage

**Exit Criteria:** Can deploy a security-hardened build; team agrees the tool is safe for broader use.

---

### Phase 2: Core Improvements & Decision Points (6–8 weeks, starts after Phase 1)

**Goal:** Close out high-impact technical debt and make key architectural decisions to unblock future growth.

**Success Criteria:**
- Tags are normalized (separate table, efficient lookups)
- Markdown rendering matches or exceeds current capability via external library
- Search decision made and evaluated (decide: FTS5 vs Elasticsearch; if FTS5, implement; if ES, complete PoC)
- Database migration path documented (stay SQLite or plan PostgreSQL)
- Basic edit tracking in place (who edited, when)
- Comprehensive API documentation (OpenAPI spec or equivalent)

**Parallel Work Streams:**

6. **Tag Normalization** (2-3w)
   - Create new `tags` table: `id, name (UNIQUE)`
   - Create junction table `article_tags`: `article_id, tag_id`
   - Write migration script to split existing comma-separated tags into new schema
   - Update `models.py` and `services.py` to read/write normalized tags
   - Add endpoint to list all tags and count articles per tag
   - *Can run in parallel with other streams*

7. **Markdown Library Replacement** (1.5-2w)
   - Compare `mistune`, `markdown`, and `markdown2` libraries
   - Write quick spike: render sample articles with each, compare output quality
   - Decide and add to `requirements.txt`
   - Replace `utils/markdown_parser.py` with wrapper around chosen library
   - Ensure existing tests still pass
   - *Can run in parallel with other streams*

8. **Search Decision & Implementation** (3-4w, includes spike)
   - **Spike (1w, 1-2 people):** Benchmark FTS5 vs Elasticsearch on sample dataset
     - Load 500 test articles into both
     - Test latency, ranking quality, memory/disk overhead
     - Document findings in decision doc
   - **Decision:** Team reviews spike, decides FTS5 (simple, no infra) vs ES (powerful, requires deployment)
   - **Implement chosen path (2-3w):**
     - **If FTS5:** Enable SQLite FTS5, rewrite search query, test it, performance test
     - **If ES:** Scaffold Python Elasticsearch client, write indexing logic, implement search endpoint, document deployment steps
   - *Update `config.py` and `requirements.txt` accordingly*
   - *Blocks:* Database migration planning (stream 10)

9. **Edit Tracking** (2-3w)
   - Add `edited_by` and `edit_count` fields to articles table
   - Write migration to backfill existing articles
   - Update `edit_article()` to track editor name (from JWT token)
   - Add endpoint to return edit metadata (not full version history, just "last edited by X at Y")
   - Document that full versioning is deferred
   - *Can run in parallel; depends on Phase 1 for token info*

10. **Database Migration Planning** (1-2w spike + decision)
    - Research SQLite limitations: concurrency, row locking, schema evolution
    - Research PostgreSQL SQLAlchemy setup for Python
    - Estimate effort to migrate (schema, queries, deployment)
    - Decide: Stick with SQLite until >1000 articles or 100+ concurrent user-minutes/day, OR start PostgreSQL early
    - Document decision and plan in `docs/database_strategy.md`
    - *Informed by search decision (stream 8): FTS5 → likely stay SQLite longer; ES requires more scale anyway*
    - *Can run in parallel as research; decision needs input from streams 6, 8*

11. **API Documentation** (1-2w)
    - Write OpenAPI 3.0 spec or Swagger file for all endpoints
    - Document request/response schemas, error codes, auth requirements
    - Generate HTML docs (SwaggerUI or ReDoc) for reference
    - Publish link in README
    - *Can run in parallel*

**Deliverables:**
- Merged PRs for each stream
- Spike report for search/database decision (stream 8, 10)
- Updated `requirements.txt`
- Database migration script (if applied immediately) or plan doc
- API documentation (Swagger/OpenAPI file + HTML)
- `docs/database_strategy.md` with decision and rationale

**Exit Criteria:** Core architectural decisions are made; technical debt in tags and markdown is cleared; basic edit tracking is live; team has clear understanding of search/database path forward.

---

### Phase 3: Scaling & Polish (8–12 weeks, begins after Phase 2)

**Goal:** Implement the promised features from Phase 2, ensure the tool is scalable and user-friendly, and unblock future feature requests.

**Success Criteria:**
- Search implementation is live and performs well
- Simple web UI exists (or decision to defer made explicitly)
- Edit history visualization available
- Database migration (if chosen) is complete or plan is documented
- PDF export working (low priority but quick win)
- Comprehensive onboarding docs for new contributors

**Parallel Work Streams:**

12. **Search Implementation** (3-4w, from Phase 2 spike)
    - If FTS5: Optimize queries, add result ranking, document limitations
    - If Elasticsearch: Deploy ES cluster, write indexing job, test failover
    - Performance testing under realistic load
    - Rollback procedure documented
    - *Can run in parallel with UI work (stream 13)*

13. **Web UI** (Optional, 4-6w if prioritized; can defer further)
    - Use Vue, React, or Svelte for lightweight frontend
    - Implement article listing, search, create, edit views
    - Integrate with API; add login flow
    - Host on same server or separate domain
    - **Alternative:** Defer indefinitely; API-first is sufficient
    - *Team decision call; can run in parallel with search if prioritized*

14. **Edit History & Versioning** (2-3w)
    - Create `article_versions` table to store full snapshot on each edit
    - Write cleanup job to prune old versions (keep last 20? configurable?)
    - Add endpoint to list versions of an article
    - Add endpoint to diff two versions
    - Web UI or API-only diff viewer
    - *Depends on streams 1, 9 (edit tracking & auth)*

15. **Export Features** (1-2w if prioritized)
    - Implement PDF export (use `reportlab` or `weasyprint`)
    - Implement Markdown export
    - Batch export (export all articles as ZIP)
    - *Low priority; can defer indefinitely*

16. **Database Migration (if chosen)** (1-2w to execute, depends on Phase 2 decision)
    - If PostgreSQL chosen in Phase 2:
      - Set up test PostgreSQL locally
      - Write migration script (data dump + reload into PostgreSQL)
      - Test read/write in new database
      - Plan zero-downtime cutover (backup SQLite, dump, restore, verify, switch)
      - Prepare rollback plan
    - *Separate team track; can run in parallel if enough resources*

17. **Contributor Onboarding** (1w)
    - Write setup guide: repo clone, dependency install, local dev (SQLite), running tests locally
    - Document git workflow and PR review expectations
    - Create CONTRIBUTING.md update with team structure, decision-making process
    - Record a short video walkthrough (optional but helpful)

**Deliverables:**
- Search live in production (FTS5 or ES)
- Version control/edit history working
- Optional: Web UI v1
- Optional: PDF export
- Comprehensive contributor + user documentation

**Exit Criteria:** TeamWiki is performant, user-friendly, and documented well enough that new contributors can onboard quickly. Architectural decisions are proven in practice.

---

## Collaboration Strategy: How 3–5 Part-Time Contributors Work in Parallel

### Principles
1. **Clear ownership per stream:** One person "owns" each workstream; they drive decisions and own the PR.
2. **Minimize blocking points:** Group dependent work (e.g., permission checks depend on auth rewrite) and sequence them, but run independent work in parallel.
3. **Async-friendly:** Use GitHub issues, PRs, and docs; no synchronous standup required (quick async check-in acceptable).
4. **Code review is mandatory:** Every PR reviewed and approved by at least one other person before merge.

### Weekly Cadence (15–30 min async + optional 30-min sync)
- **Monday:** Update GitHub Project board with progress and blockers
- **Wednesday:** Async Slack summary of what's in review, what's stuck
- **Friday:** (Optional) 30-min call to resolve any blockers, plan next week, celebrate merged PRs

### Conflict Prevention
- **Label issues by stream** (`phase1-auth`, `phase1-permissions`, etc.) to prevent accidental duplication
- **Assign one person per stream** at kick-off; reassign if someone becomes unavailable
- **Document decisions in ADRs** (Architecture Decision Records) so future changes are intentional
- **Merge to main only** after review; use feature branches (`feature/jwt-auth`, `feature/tag-normalization`)

### Handling Blocked Work
- If a person is blocked waiting for another stream's PR:
  - Spin up a parallel task (e.g., docs, tests, refactoring)
  - Ping blocker with a comment asking for ETA
  - If blockage is >1 week, discuss in standup and consider swapping priorities
- Use GitHub Projects to track PR review SLA (target: review within 48h)

### Decision-Making for Phase 2 Spike (Search)
- Designate 2 people to run the spike (1-2 weeks)
- They report back with findings and a recommendation
- Team votes or reaches consensus on the decision
- Non-spike team members continue with other Phase 1 work; reassign spike folks after decision

---

## Key Uncertainties & Decision Points

### 1. **Search Technology: FTS5 vs Elasticsearch** (Phase 2, Week 3-4)
- **FTS5 (SQLite built-in):** Simple, no ops overhead, limited ranking; suitable if <500 articles, reasonable latency acceptable
- **Elasticsearch:** Powerful, better ranking and faceting, requires separate service and deployment complexity
- **Decision criteria:** Run performance spike on sample dataset; benchmark latency, memory, disk at article counts 500, 1000, 5000
- **When?** After Phase 1 completes and tagging is normalized (more realistic test data)
- **Impact:** Drives Phase 3 implementation effort; could add 1–2 weeks to timeline if ES chosen

### 2. **Database: Stay SQLite or Migrate to PostgreSQL?** (Phase 2, Week 6-7)
- **SQLite:** Simpler ops, no additional service to deploy, sufficient for <1000 concurrent users-per-day
- **PostgreSQL:** Better support for concurrency, advanced features (JSONB, arrays), requires dedicated ops
- **Decision criteria:** Research concurrency limits, multi-connection handling, migration effort
- **When?** After search decision; inform by expected scale (are we expecting 100 users or 1000?)
- **Default:** Assume stay SQLite through Phase 3; migrate later if needed
- **Impact:** Defers complex ops work; if deferred, document the trigger (e.g., "migrate if slow queries appear")

### 3. **Auth Library Choice** (Phase 1, Week 1)
- **Current:** Custom JWT implementation + Flask session
- **Options:** Flask-Login (session-only), Flask-JWT-Extended (robust JWT), custom (simpler to maintain)
- **Decision:** Use Flask-JWT-Extended *or* custom JWT; try to avoid session + JWT mix
- **Impact:** Low (both comparably simple); team preference is fine

### 4. **Web UI: Build or Defer?** (Phase 3, or later)
- **Build lightweight UI:** Use Vue/React, deploy alongside API; improves UX for non-technical users
- **Defer:** Focus on API stability; UI is nice-to-have
- **Trade-off:** 4–6 weeks of effort vs. "it's a feature, not a blocker"
- **Default decision:** Defer to Phase 3 or later; validate with users that API-only is sufficient
- **When?** End of Phase 2, before committing time to Phase 3
- **Impact:** If deferred, unblocks 2 people for other streaming in Phase 3

### 5. **Versioning Depth** (Phase 2–3)
- **Phase 2:** Light tracking (who edited, when)
- **Phase 3:** Full versioning (keep snapshots, diff viewer)
- **Future:** Potential for full audit trail, branching history (like Git for docs)
- **Decision:** Full versioning is out-of-scope for now; Phase 3 adds basic history, more can come later
- **Impact:** Defers complex version diffing; lightweight approach is MVP

---

## Out-of-Scope (Deferred & Why)

### Won't Do (Unless Fundamentally Justified)

| Item | Why Deferred |
|------|--------------|
| **Microservices / Multi-tenancy** | Current scale (15 users, 1 org) does not justify architectural complexity. If growth demands it, re-evaluate in Phase 3. |
| **Full RBAC (Role-Based Access Control)** | Overkill for trusted internal team. Basic role field (admin/editor/viewer) is sufficient. Upgrade if org structure demands it. |
| **GraphQL API** | REST is sufficient and simpler. Migrate if frontend-heavy use case emerges. |
| **Automated backup with S3 / Cloud** | Current cron + local backup is adequate. Upgrade if backup failures occur. |
| **Notifications / Webhooks** | Not referenced in issues; low value now. Add if requested by users. |
| **Advanced Permissions (e.g., article-level ACLs)** | Trust model assumes all editors are trusted. Revisit if multi-team sharing needed. |
| **Multi-language Support (i18n)** | English-only team; not a priority. Add if internationalization is business need. |

### Deferred to Phase 3 or Beyond

| Item | Phase | Reason |
|------|-------|--------|
| **Web UI** | 3+ | API-first is MVP. Build UI after validating API stability. |
| **PDF / Document Export** | 3+ | Nice-to-have; low priority. Low effort if using existing library (weasyprint). |
| **Full Edit History with Branching** | 3+ | Track basic edits in Phase 2; full versioning is Phase 3+. |
| **Database Migration to PostgreSQL** | 3+ (if ever) | Stay on SQLite as long as performance is acceptable. Migrate when hitting concurrency walls. |
| **Advanced Search (Faceted, Autocomplete)** | 3+ | FTS5 baseline in Phase 2; add polish later. |
| **CI/CD Deploy Automation** | Phase 1 (basic) → 3+ (advanced) | Phase 1 gets GitHub Actions for tests. Phase 3+ can add automatic deployment. |
| **Mobile App** | Never (currently) | Too early; validate desktop usage first. |
| **SSO / LDAP Integration** | 3+ (if ever) | Manual user creation is sufficient for 15-person team. Add if org mandates SSO. |

### Explicitly Out: Won't Implement Now

- **Real-time Collab Editing** (like Google Docs) — architectural overhaul, not justified at this scale
- **Encrypted Backup** — nice-to-have; standard backups are sufficient for internal tool
- **Multi-database Support** (MySQL, Oracle, etc.) — SQLite → PostgreSQL path is sufficient
- **Strict API Versioning** (v1, v2) — REST without versions is fine for internal tool; breaking changes rare

---

## Success Metrics & Checkpoints

### Phase 1 Success
- ✅ 0 critical security findings in code review
- ✅ Auth tests cover register, login, invalid-creds, token-refresh; >80% auth module coverage
- ✅ All article endpoints require and validate auth tokens
- ✅ CI pipeline is green on `main` branch for ≥2 weeks
- ✅ Backup restore procedure tested and documented

### Phase 2 Success
- ✅ Search decision made and documented
- ✅ Tag normalization live and tested (old schema not used)
- ✅ Markdown library in use; rendering matches or exceeds old output
- ✅ Edit tracking in place (who, when visible in API)
- ✅ API documentation (OpenAPI) published and up-to-date

### Phase 3 Success
- ✅ Search implementation live (FTS5 or ES) and performs well
- ✅ Version history available; diff works
- ✅ Zero regressions from Phase 1/2 changes
- ✅ Contributor onboarding doc is complete; new contributor can set up locally in <30 min

---

## Contingency: What If...

### ...a contributor disappears mid-phase?
- Immediately reassign their stream to someone else or merge into another stream
- Pause new streams; focus on completing the assigned work
- Update GitHub Project to reflect new ownership
- No shame in extending phase timeline

### ...Phase 1 uncovers more security issues?
- Prioritize them immediately; add to Phase 1 scope
- Delay Phase 2 start if critical
- Communicate delay clearly to team

### ...Search spike shows both FTS5 and ES are slow at 500 articles?
- Reconsider architecture (is SQLite the bottleneck, or queries?)
- Might need query optimization (indexing, caching) before DB switch
- Use spike findings to reprioritize; don't commit to ES if FTS5 can be fixed

### ...We get a big surge in articles (1000+ in a week)?
- This is good! Plan database migration immediately
- De-prioritize Phase 3 polish; focus on stability
- Use Phase 3 timeline to execute migration

---

## Living Plan: How We'll Update This

- **Quarterly Review:** First Friday of March, June, September, December (or after major milestone)
- **Unplanned Updates:** If a major blocker or opportunity emerges mid-phase, team can call an unplanned sync to adjust
- **Template for Updates:**
  1. What did we learn? (What worked? What didn't?)
  2. Do any phase goals need to shift?
  3. Are there new risks or opportunities?
  4. What's the next 4-week focus?

---

## Appendix: Glossary & References

- **FTS5:** Full-text search module in SQLite; enables ranking and phrase queries
- **JWT:** JSON Web Token; stateless auth mechanism (vs. session-based)
- **Bcrypt/Argon2:** Password hashing algorithms resistant to GPU-based attacks
- **ADR:** Architecture Decision Record; brief doc explaining a tech choice and rationale
- **SLA:** Service-level agreement (here, used for PR review time)
- **Open Issues:** See [docs/issues_snapshot.md](docs/issues_snapshot.md)
- **Deployment Manual:** See [docs/deployment_notes.md](docs/deployment_notes.md)
- **Contributing Guide:** See [docs/contributing.md](docs/contributing.md)

