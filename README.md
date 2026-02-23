# TeamWiki

A lightweight internal knowledge base for small teams. TeamWiki lets team members create, edit, and search documentation articles in Markdown format.

## Overview

TeamWiki started as a simple script to serve Markdown files over HTTP for our infrastructure team. Over time, several contributors added features like user accounts, full-text search, and a tagging system. The project is functional and used daily by ~15 people on our team.

The codebase has grown organically as different people added features when needed. We recently moved from flat-file storage to SQLite (with plans to support PostgreSQL), and some parts of the code still reflect the older architecture.

## Quick Start

```bash
pip install -r requirements.txt
python app/main.py
```

The server runs on `http://localhost:5000` by default.

## Configuration

Set environment variables or edit `config.py`. Key settings:

- `TEAMWIKI_DB_PATH` — path to the SQLite database (default: `./wiki.db`)
- `TEAMWIKI_SECRET` — secret key for sessions
- `TEAMWIKI_PORT` — server port (default: 5000)

## Contributing

See `docs/contributing.md` for guidelines. We use GitHub issues for tracking work and pull requests for code review.
