# career-pipeline-api: Status and Next Steps

<p align="center"><strong>Disposable handoff snapshot</strong> · remove once the Gold and AWS phases land</p>

> [!NOTE]
> This is a temporary working note, not a permanent doc. The durable charter is
> [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md). Delete this file when its contents are stale.

---

## What is done

| Area | State |
| :-- | :-- |
| Repo skeleton (Bronze) | README, MIT LICENSE, `.gitignore`, `.env.example`, `SECURITY.md`, `CHANGELOG.md` |
| Project brief | [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md): decisions, AWS analog map, roadmap |
| FastAPI app | app factory + `/healthz`, applications CRUD router, USAJOBS jobs router |
| Data layer | SQLAlchemy 2.0 models, Pydantic v2 schemas, Alembic initial migration `0001` |
| Local infra | `docker-compose.yml` (Postgres 16), `Makefile` (up/down/install/dev/migrate/test/lint) |
| Integration | `integrations/usajobs.py` httpx client with header auth |
| Tests | pytest suite on in-memory SQLite, 6 passing |
| CI (Silver) | GitHub Actions ruff + pytest, green on `main` |
| Remote | Public repo, topics set, secret scanning + push protection on, branch protection on `main` |
| Hooks | Workspace guardrail `core.hooksPath` wired |

## What is verified

- `ruff check .` clean; `pytest` 6 passed.
- Alembic migration emits valid DDL offline (both tables, indexes, `alembic_version`).
- App boots; all six routes registered; `/healthz` returns 200.
- CI run on the initial push succeeded.

## Outstanding (owner actions)

- [ ] Request a free USAJOBS API key at developer.usajobs.gov.
- [ ] Copy `.env.example` to `.env`; set `USAJOBS_API_KEY` and `USAJOBS_USER_AGENT`.
- [ ] Start Docker Desktop, then run the live database leg:

```bash
cd ~/Workspace/portfolio/career-pipeline-api
make up && make migrate && make dev   # open http://localhost:8000/docs
```

## Next steps (roadmap)

- [ ] Live end-to-end check: persisted CRUD against Postgres and a real USAJOBS ingest.
- [ ] Gold tier: Dependabot, security scanning, tagged release `v0.1.0`, ADRs in `docs/`.
- [ ] AWS deploy layer: a thin `deploy/aws/` keeping the app cloud-agnostic.

## Phase flow

```mermaid
%%{init: {'theme':'neutral', 'flowchart': {'curve': 'basis'}, 'themeVariables': {'fontFamily': 'ui-sans-serif, system-ui, sans-serif'}}}%%
flowchart LR
  B[Bronze: skeleton] --> S[Silver: CI + remote]
  S --> L[Live verify: Postgres + USAJOBS]
  L --> G[Gold: Dependabot, releases, ADRs]
  G --> A[AWS deploy layer]
```

## References

| Resource | Notes |
| :-- | :-- |
| [README.md](README.md) | Run instructions and supported platforms |
| [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) | Durable charter, decision log, AWS analog map |
| [GitHub repo](https://github.com/cruzaddy91/career-pipeline-api) | Public remote |

---

*Snapshot date: 2026-06-24.*
