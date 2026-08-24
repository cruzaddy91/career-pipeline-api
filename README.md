# career-pipeline-api

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.12-3776AB?style=flat-square" alt="Python 3.12" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/framework-FastAPI-009688?style=flat-square" alt="FastAPI" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-555555?style=flat-square" alt="MIT License" /></a>
</p>

<p align="center"><strong>A canonical REST service for tracking a job-application pipeline</strong> · <code>portfolio/career-pipeline-api</code></p>

---

## Contents

| Section | Purpose |
| :-- | :-- |
| [Overview](#overview) | What this is and why it exists |
| [Workflow](#workflow) | Run it locally end to end |
| [Architecture](#architecture) | Request flow diagram |
| [Deep dive](#deep-dive) | Stack, layout, and AWS analog notes |
| [References](#references) | Links to docs and workspace canon |

---

## Overview

| Field | Value |
| :-- | :-- |
| **Audience** | Recruiters and the maintainer; a backend skills portfolio piece |
| **Goal** | Build a production-shaped REST API to track job applications and ingest real postings |
| **Owner** | Addy Cruz |

A small, async REST service that tracks job applications and ingests real openings from the
official [USAJOBS API](https://developer.usajobs.gov/). It exists to practice the canonical
Python backend stack (FastAPI, SQLAlchemy, Alembic, Postgres) end to end, with a clear path to
an AWS deployment. See [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md) for the full charter,
decision log, and the local-to-AWS analog map.

**Not in scope:** this does not integrate with Indeed (no public job-seeker API exists) and does
not scrape any site. Job data comes only from sanctioned, documented APIs.

> [!IMPORTANT]
> Real secrets live only in a local, gitignored `.env`. Copy [`.env.example`](.env.example) and
> fill in your USAJOBS key. Never commit `.env`.

### Supported platforms

| What | Supported |
| :-- | :-- |
| Operating systems | macOS 14+, Ubuntu 22.04, WSL2 |
| CPU architecture | `arm64` and `x86_64` (best effort on both) |
| Python runtime | Python 3.12+ |
| Database | PostgreSQL 16 (via Docker locally) |

---

## Workflow

- [ ] `cp .env.example .env` and fill in your USAJOBS key and email.
- [ ] `make up` to start local Postgres (Docker).
- [ ] `make install` to create `.venv` and install the package.
- [ ] `make migrate` to apply database migrations.
- [ ] `make dev` to serve the API, then open `http://localhost:8000/docs`.
- [ ] `make test` and `make lint` before committing.

---

## Architecture

```mermaid
%%{init: {'theme':'neutral', 'flowchart': {'curve': 'basis'}, 'themeVariables': {'fontFamily': 'ui-sans-serif, system-ui, sans-serif'}}}%%
flowchart LR
  C[Client / Swagger UI] --> R[FastAPI routers]
  R --> S[Service layer]
  S --> DB[(PostgreSQL)]
  S --> U[USAJOBS API]
```

---

## Deep dive

<details>
<summary><strong>Tech stack, repository layout, and AWS analogs</strong></summary>

### Tech stack

- Python 3.12, FastAPI, Uvicorn
- Pydantic v2 + pydantic-settings
- SQLAlchemy 2.0 + Alembic migrations
- PostgreSQL 16 (Docker locally)
- httpx (USAJOBS client)
- pytest, ruff, GitHub Actions

### Repository layout

```text
career-pipeline-api/
├── README.md
├── LICENSE
├── pyproject.toml
├── docker-compose.yml
├── Makefile
├── docs/
│   └── PROJECT_BRIEF.md
├── src/career_pipeline/
│   ├── main.py            # FastAPI app factory, /healthz
│   ├── config.py          # settings from .env (AWS analog: Secrets Manager / SSM)
│   ├── db.py              # SQLAlchemy engine/session (AWS analog: RDS)
│   ├── models.py
│   ├── schemas.py
│   ├── routers/
│   └── integrations/usajobs.py
└── tests/
```

### AWS analogs

Each local choice maps to a managed AWS service. The mapping is documented in code comments and
in [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md) so the codebase itself teaches the cloud
version: Postgres in Docker -> RDS, `.env` -> Secrets Manager / SSM, local logs -> CloudWatch,
the Uvicorn process -> ECS Fargate or App Runner.

One thing that mapping deliberately does not cover: this API is **intentionally
unauthenticated** and is not deployed. See [`SECURITY.md`](SECURITY.md) for why that is
acceptable locally and what would be prerequisites before any of the AWS analogs above became
real.

</details>

---

## Markdown lint checklist (workspace)

These align with the workspace [`.markdownlint.json`](../../.markdownlint.json) when reachable
from this path:

- **Fenced code blocks:** declare a language (`bash`, `text`, `mermaid`, …).
- **Headings and lists:** keep one blank line after a heading before lists or body text.
- **Tables:** align pipes with the header row.

---

## References

| Resource | Notes |
| :-- | :-- |
| [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) | Charter, decision log, AWS analog map, roadmap |
| [USAJOBS API](https://developer.usajobs.gov/) | Official job data source |
| [FastAPI](https://fastapi.tiangolo.com/) | Web framework |
| [DOCUMENT_TEMPLATE.md](../../automation/templates/github-markdown/DOCUMENT_TEMPLATE.md) | Canonical Markdown shell |
| [Workspace standards](../../automation/workspace-standards/README.md) | Bronze / Silver / Gold rubric |

---

*Last updated: 2026-06-24.*

<!-- readme-normalize: workspace-template v1 -->
