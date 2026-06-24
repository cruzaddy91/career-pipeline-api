"""FastAPI application factory and the health check endpoint.

Run locally with: ``uvicorn career_pipeline.main:app --reload --app-dir src``
(or ``make dev``). FastAPI auto-generates interactive OpenAPI docs at ``/docs``.

AWS analog: the Uvicorn process that serves this app maps to a container running on ECS
Fargate or App Runner. The ``/healthz`` endpoint is what a load balancer or ECS health check
would poll to decide whether the task is healthy.
"""

from fastapi import FastAPI
from sqlalchemy import text

from career_pipeline import __version__
from career_pipeline.config import get_settings
from career_pipeline.db import engine
from career_pipeline.routers import applications, jobs


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""

    app = FastAPI(
        title="career-pipeline-api",
        version=__version__,
        description="Track a job-application pipeline and ingest postings from USAJOBS.",
    )

    app.include_router(applications.router)
    app.include_router(jobs.router)

    @app.get("/healthz", tags=["meta"])
    def healthz() -> dict[str, str]:
        """Liveness and database connectivity check.

        Returns ``db: ok`` only if a trivial query succeeds, so a misconfigured or down
        database surfaces here instead of on the first real request.
        """

        db_status = "ok"
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except Exception:  # noqa: BLE001 - report any failure as a degraded db, do not crash
            db_status = "unavailable"

        return {
            "status": "ok",
            "version": __version__,
            "env": get_settings().app_env,
            "db": db_status,
        }

    return app


# Module-level app instance for Uvicorn to import.
app = create_app()
