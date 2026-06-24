"""Shared test fixtures.

Tests run against an in-memory SQLite database, not Postgres. The schema is created from the
SQLAlchemy models, and the ``get_db`` dependency is overridden so endpoints use the test
database. This keeps the suite fast and lets CI run without a database service.

The TestClient is httpx-backed (FastAPI's TestClient wraps httpx), which suits the synchronous
endpoints in this project.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Importing models registers the tables on Base.metadata.
import career_pipeline.models  # noqa: F401
from career_pipeline.db import Base, get_db
from career_pipeline.main import app


@pytest.fixture()
def client():
    """Yield a TestClient backed by a fresh in-memory database per test."""

    # StaticPool keeps a single shared connection so the in-memory database persists
    # across requests within one test.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()
