# career-pipeline-api: Project Brief

<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/repo-career--pipeline--api-009688?style=flat-square" alt="Repository" /></a>
  <a href="../../../automation/workspace-standards/README.md"><img src="https://img.shields.io/badge/rubric-Bronze%E2%86%92Silver%E2%86%92Gold-0369a1?style=flat-square" alt="Workspace standards" /></a>
</p>

<p align="center"><strong>Charter, decision log, AWS analog map, and roadmap</strong> · <code>docs/PROJECT_BRIEF.md</code></p>

---

## Contents

| Section | Purpose |
| :-- | :-- |
| [Overview](#overview) | What we are building and why, including why not Indeed |
| [Decision log](#decision-log) | The choices that shaped this repo, traceable |
| [Architecture](#architecture) | Request flow and component boundaries |
| [Local-to-AWS analog map](#local-to-aws-analog-map) | Interview backfill: the cloud version of each local piece |
| [Learning objectives](#learning-objectives) | The five goals this project serves |
| [Roadmap](#roadmap) | Bronze to Silver to Gold to an AWS deploy layer |
| [References](#references) | External docs and workspace canon |

---

## Overview

| Field | Value |
| :-- | :-- |
| **Audience** | The maintainer (study + interview prep) and recruiters reviewing the repo |
| **Goal** | Build a production-shaped REST API to sharpen backend and AWS skills with a legal, credible portfolio piece |
| **Owner** | Addy Cruz |

This repository is the working artifact of a deliberate skill-building exercise. The original
question was whether to build a REST API against Indeed to sharpen backend skills during an active
job hunt.

**Why not Indeed.** Indeed does not expose a public job-seeker API. The old Publisher (job search)
API was retired for the general public; Indeed Apply and partner APIs are gated behind partner
agreements (ATS vendors, job boards); and there is no sanctioned endpoint for managing a personal
seeker profile. Scraping a logged-in profile would violate Indeed's terms and is fragile to build
skills on. So the project keeps the same learning value and pivots to a **job-application pipeline
tracker** that ingests real postings from sanctioned APIs and tracks applications the user is
working through (Mastercard, Quest, Zions, UV Cyber, SGA, and federal roles).

> [!IMPORTANT]
> All job data comes from documented, terms-compliant APIs (USAJOBS first). No scraping.

---

## Decision log

| Decision | Choice | Rationale |
| :-- | :-- | :-- |
| Approach | First pass "Option A": run locally; add AWS only for cheap, high-signal pieces later | Avoids AWS idle-cost surprises while still teaching the cloud mapping |
| Repo name | `career-pipeline-api` | Frames it as a data pipeline, leaning into the Data Platform Engineer trajectory |
| Visibility | Public | Recruiter-facing; supports the Selected Projects resume section |
| License | MIT | Workspace default for permissive portfolio work; standard OSI text, no ad-hoc prose |
| Datastore | PostgreSQL 16 in Docker | Closest local analog to AWS RDS; real SQL + migrations practice |
| Job data source | USAJOBS API | Free, official, well-documented; relevant to a federal / clearance-adjacent background |
| Framework | FastAPI + Uvicorn | Canonical async Python web stack; auto-generated OpenAPI / Swagger |
| Runtime | Python 3.12.11 (pyenv global) with a per-project `.venv` | Matches the workspace Python environment standard |
| GitHub owner | `cruzaddy91` | Personal account, authed via `gh` |

---

## Architecture

The service is a thin, layered REST API. Routers handle HTTP, a service layer holds logic, and
two backends sit behind it: PostgreSQL for persistence and the USAJOBS API for ingest.

```mermaid
%%{init: {'theme':'neutral', 'flowchart': {'curve': 'basis'}, 'themeVariables': {'fontFamily': 'ui-sans-serif, system-ui, sans-serif'}}}%%
flowchart TD
  C[Client / Swagger UI] --> R[FastAPI routers]
  R --> SC[Pydantic schemas: validate in/out]
  SC --> SV[Service layer]
  SV --> ORM[SQLAlchemy models]
  ORM --> DB[(PostgreSQL 16)]
  SV --> UJ[USAJOBS httpx client]
  UJ --> API[USAJOBS REST API]
```

---

## Local-to-AWS analog map

This is the interview-backfill table. Every local choice maps to a managed AWS service, so a lack
of direct AWS production experience can be answered with "here is the local equivalent I built and
exactly which service it maps to." The same `AWS analog:` note appears in code comments at each
relevant boundary.

| Local piece | AWS analog | Talking point |
| :-- | :-- | :-- |
| Uvicorn process | ECS Fargate / App Runner | Running containers without managing servers |
| `docker-compose` Postgres | RDS for PostgreSQL | Managed relational database, backups and failover handled |
| `.env` + pydantic-settings | Secrets Manager / SSM Parameter Store | Credentials never live in source |
| Local file or stdout logs | CloudWatch Logs | Centralized, queryable observability |
| Local image build | ECR (Elastic Container Registry) | Where the container image is stored before deploy |
| Implicit local trust | IAM roles and policies | The least-privilege permission model every job description means by "AWS" |
| `make up` / local orchestration | ECS task definitions / Terraform | Infrastructure described as code |

> [!TIP]
> The two highest-leverage AWS skills to name in interviews are **IAM** (the permission model)
> and **S3** (object storage), followed by knowing one compute option end to end.

---

## Learning objectives

The project is explicitly structured around five goals:

1. **Learn** the canonical Python backend stack (FastAPI, SQLAlchemy, Alembic, Postgres) by
   building each layer, not just reading about it.
2. **Document** every decision and its AWS analog so knowledge is retained and interview-ready.
3. **Practice** professional workflows: typed code, tests, linting, migrations, CI.
4. **Develop knowledge** of industry-accepted canonical protocols: REST over HTTP, OpenAPI 3.1,
   OAuth2-style auth headers, semantic versioning, conventional repository structure.
5. **Project setup**: a correct, legal, recruiter-facing GitHub repository following the workspace
   Bronze / Silver / Gold rubric, with proper licensing and first-push security hygiene.

---

## Roadmap

The build follows the workspace rubric, each tier a natural checkpoint.

- [x] **Bronze (skeleton).** README, LICENSE (MIT), `.gitignore`, `.env.example`, `SECURITY.md`,
  `CHANGELOG.md`, and this brief. Lint-clean Markdown. Clean first commit.
- [ ] **Runnable shell.** `pyproject.toml`, `.venv`, FastAPI `/healthz`, `config.py`,
  `docker-compose.yml` for Postgres, `Makefile`. Swagger UI at `/docs`.
- [ ] **Data model + migrations.** SQLAlchemy models, Pydantic schemas, Alembic first migration,
  applications CRUD router, tests via httpx `AsyncClient`.
- [ ] **USAJOBS integration.** httpx client and a router to search and ingest postings into Postgres.
- [ ] **Silver (CI).** GitHub Actions (ruff + pytest), pinned dependencies, branch protection on `main`.
- [ ] **GitHub remote.** First-push security checklist, then `gh repo create`, topics, secret
  scanning, guardrail hooks. (Separately confirmed step.)
- [ ] **Gold (later).** Dependabot, security scanning, tagged releases, ADRs in `docs/`.
- [ ] **AWS deploy layer (later).** A thin `deploy/aws/` so the app stays cloud-agnostic and the
  deploy is a second, separable talking point.

---

## References

| Resource | Notes |
| :-- | :-- |
| [USAJOBS API](https://developer.usajobs.gov/) | Official job data source; free key, header auth |
| [FastAPI](https://fastapi.tiangolo.com/) | Web framework and OpenAPI generation |
| [SQLAlchemy 2.0](https://docs.sqlalchemy.org/en/20/) | ORM and core |
| [Alembic](https://alembic.sqlalchemy.org/) | Database migrations |
| [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) | Changelog format |
| [Semantic Versioning](https://semver.org/) | Version scheme |
| [Workspace standards](../../../automation/workspace-standards/README.md) | Bronze / Silver / Gold rubric |
| [Repo instantiation playbook](../../../automation/templates/github-repo/README.md) | Repo creation + first-push security |

---

*Last updated: 2026-06-24.*
