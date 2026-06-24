"""Database engine, session factory, and the FastAPI session dependency.

AWS analog: the engine below connects to local Postgres in Docker. In a deployed
environment the same code connects to an RDS for PostgreSQL instance; only DATABASE_URL
changes. Connection pooling here is the application-side analog of sizing RDS connections.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from career_pipeline.config import get_settings


class Base(DeclarativeBase):
    """Declarative base that all ORM models inherit from."""


# A single engine per process manages the connection pool.
# pool_pre_ping detects connections dropped by the database and transparently reconnects,
# which matters when a managed database (RDS) recycles idle connections.
engine = create_engine(get_settings().database_url, pool_pre_ping=True, future=True)

# sessionmaker is a factory; each request gets its own short-lived Session.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """Yield a database session and guarantee it is closed after the request.

    Used as a FastAPI dependency: ``db: Session = Depends(get_db)``. The try/finally
    ensures the connection returns to the pool even if the request raises.
    """

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
