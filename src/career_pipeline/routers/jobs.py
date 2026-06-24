"""Endpoints for searching and ingesting job postings from USAJOBS.

``/jobs/search`` is read-only (calls the API, returns results). ``/jobs/ingest`` persists
results into Postgres, skipping postings already stored. ``/jobs`` lists what has been ingested.
"""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from career_pipeline.db import get_db
from career_pipeline.integrations import usajobs
from career_pipeline.models import JobPosting
from career_pipeline.schemas import JobPostingRead

router = APIRouter(prefix="/jobs", tags=["jobs"])

# Reusable typed dependency for a database session (modern FastAPI style).
DbSession = Annotated[Session, Depends(get_db)]
# Reusable typed query parameter: a required, non-empty keyword.
KeywordQuery = Annotated[str, Query(min_length=1)]


def _parse_posted_at(value: str | None) -> datetime | None:
    """Parse a USAJOBS publication date string into a datetime, tolerating bad input."""

    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


@router.get("/search")
def search_jobs(
    keyword: KeywordQuery,
    location: str | None = None,
) -> list[dict]:
    """Search USAJOBS live and return normalized postings without persisting them."""

    try:
        return usajobs.search(keyword=keyword, location=location)
    except usajobs.USAJOBSConfigError as exc:
        # 503: the dependency is not configured, which is an operator problem, not the client's.
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc)) from exc


@router.post("/ingest", response_model=list[JobPostingRead], status_code=status.HTTP_201_CREATED)
def ingest_jobs(
    keyword: KeywordQuery,
    db: DbSession,
    location: str | None = None,
) -> list[JobPosting]:
    """Search USAJOBS and persist any postings not already stored.

    Idempotent by (source, source_id): re-running the same search does not create duplicates.
    """

    try:
        results = usajobs.search(keyword=keyword, location=location)
    except usajobs.USAJOBSConfigError as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc)) from exc

    created: list[JobPosting] = []
    for item in results:
        exists = db.scalar(
            select(JobPosting).where(
                JobPosting.source == item["source"],
                JobPosting.source_id == item["source_id"],
            )
        )
        if exists is not None:
            continue
        posting = JobPosting(
            source=item["source"],
            source_id=item["source_id"],
            title=item["title"],
            organization=item.get("organization"),
            location=item.get("location"),
            url=item.get("url"),
            posted_at=_parse_posted_at(item.get("posted_at")),
        )
        db.add(posting)
        created.append(posting)

    db.commit()
    for posting in created:
        db.refresh(posting)
    return created


@router.get("", response_model=list[JobPostingRead])
def list_jobs(db: DbSession) -> list[JobPosting]:
    """List ingested postings, newest first."""

    stmt = select(JobPosting).order_by(JobPosting.ingested_at.desc())
    return list(db.scalars(stmt).all())
