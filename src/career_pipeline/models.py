"""SQLAlchemy ORM models: the database schema as Python classes.

Two tables model the domain:

- ``JobPosting``: a posting ingested from an external source (USAJOBS today).
- ``Application``: an application the user is tracking, optionally linked to a posting.

AWS analog: these tables live in local Postgres now and in RDS when deployed. The schema
is identical in both; Alembic migrations (not table auto-creation) keep them in sync.
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from career_pipeline.db import Base


class JobPosting(Base):
    """A job posting ingested from an external source."""

    __tablename__ = "job_postings"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Where the posting came from and its id in that system. The pair is unique so the same
    # posting is never ingested twice.
    source: Mapped[str] = mapped_column(String(32), index=True)
    source_id: Mapped[str] = mapped_column(String(128), index=True)

    title: Mapped[str] = mapped_column(String(512))
    organization: Mapped[str | None] = mapped_column(String(512), nullable=True)
    location: Mapped[str | None] = mapped_column(String(512), nullable=True)
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    # When the source published the posting (may be absent in the source payload).
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Server-side default: the database sets this on insert.
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    applications: Mapped[list["Application"]] = relationship(back_populates="job_posting")


class Application(Base):
    """An application the user is tracking through the hiring pipeline."""

    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Optional link to an ingested posting; an application can be hand-entered with no posting.
    job_posting_id: Mapped[int | None] = mapped_column(
        ForeignKey("job_postings.id", ondelete="SET NULL"), nullable=True
    )

    company: Mapped[str] = mapped_column(String(512))
    role_title: Mapped[str] = mapped_column(String(512))

    # Pipeline stage. Stored as a short string; the API validates it against ApplicationStatus.
    status: Mapped[str] = mapped_column(String(32), default="saved", index=True)

    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    job_posting: Mapped["JobPosting | None"] = relationship(back_populates="applications")
