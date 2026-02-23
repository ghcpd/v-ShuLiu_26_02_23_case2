# TeamWiki Roadmap

This document is a living plan for TeamWiki’s evolution. It is intended to help the handful of active contributors coordinate work, reduce risks and make deliberate trade‑offs rather than continuing to grow the codebase organically.

## Background

TeamWiki is a lightweight internal knowledge‑base used daily by ~15 people. The code started as a simple markdown‑over‑HTTP script and gradually expanded:

* originally flat files → now SQLite (with a future PostgreSQL plan)
* basic CRUD APIs, user registration/login, rudimentary full‑text search
* no frontend; only an API backed by Flask
* several TODOs and open issues recorded in `docs/issues_snapshot.md`

Strengths

* functional and valuable: people use it and rely on it.
* small codebase with few dependencies makes onboarding easy.
* most core features already exist – articles, tags, users, basic search.

Problems / technical debt

* organic growth left inconsistent patterns, especially around data access.
* authentication/authorization is fragile and does not enforce permissions.
* search uses inefficient LIKE queries; comments hint at possible ES integration.
* markdown rendering is hand‑rolled and lacks features.
* tests are nearly non‑existent and there is no CI/CD.
* deployment is manual; prod runs with `debug=True` and default secrets.
* open issues pile up (see `docs/issues_snapshot.md`) without a clear order.

Risks

* security: weak password hashing, no session/policy enforcement, default secret key.
* reliability: untested backups, unrotated logs, SQLite concurrency limits.
* maintainability: divergence between legacy flat‑file code and current DB logic.
* scaling: search may become very slow and PostgreSQL migration is unstarted.
* contributor burnout: unclear priorities and overlapping work leads to wasted effort.

Opportunities

* low‑hanging fruit such as adopting a markdown library and adding a simple CI
* defining a clean data model (tags table, article versions) makes future features easier
* modularizing the code lets different people tackle auth, search, UI, and ops concurrently
* codifying a roadmap gives new contributors context and improves coordination

Why a roadmap matters now

The project has reached a size where „move fast and break things” can no longer be the default. Several discussions linger unresolved (#3, #5, #7, #8, #10, #12). The team is 3–5 people part‑time; without guidance they drift between issues, duplicate effort, and risk leaving the system in an insecure or unstable state. A structured roadmap will:

1.  Make explicit what the next steps are and why.
2.  Allow contributors to pick disjoint tasks and work in parallel, reducing blocking.
3.  Surface key decisions whose outcomes affect multiple areas (e.g. search engine choice).
4.  Identify what we *won’t* do yet, so resources aren’t wasted.
5.  Serve as a communication artifact for stakeholders and future maintainers.

With a roadmap, the team can still be agile — the plan is not a commitment, but a shared direction.

---

Next, the actual roadmap file will be added to the repo with detailed phases, collaboration guidance, decision points, and out‑of‑scope items.