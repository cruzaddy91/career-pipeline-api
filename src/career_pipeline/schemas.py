"""Pydantic v2 schemas: the validated shapes of request and response bodies.

These are deliberately separate from the SQLAlchemy models. The ORM models describe how data
is stored; these schemas describe the public API contract. Keeping them apart means a database
column can change without silently changing the API, and vice versa.
"""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class ApplicationStatus(StrEnum):
    """Allowed pipeline stages for a tracked application."""

    SAVED = "saved"
    APPLIED = "applied"
    PHONE_SCREEN = "phone_screen"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


# ── Job postings ──────────────────────────────────────────────────────────────


class JobPostingRead(BaseModel):
    """A job posting as returned by the API."""

    # from_attributes lets Pydantic read straight off a SQLAlchemy model instance.
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    source_id: str
    title: str
    organization: str | None = None
    location: str | None = None
    url: str | None = None
    posted_at: datetime | None = None
    ingested_at: datetime


# ── Applications ──────────────────────────────────────────────────────────────


class ApplicationCreate(BaseModel):
    """Payload to create a tracked application."""

    company: str = Field(min_length=1, max_length=512)
    role_title: str = Field(min_length=1, max_length=512)
    status: ApplicationStatus = ApplicationStatus.SAVED
    job_posting_id: int | None = None
    applied_at: datetime | None = None
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    """Partial update for a tracked application; every field is optional."""

    company: str | None = Field(default=None, min_length=1, max_length=512)
    role_title: str | None = Field(default=None, min_length=1, max_length=512)
    status: ApplicationStatus | None = None
    applied_at: datetime | None = None
    notes: str | None = None


class ApplicationRead(BaseModel):
    """An application as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role_title: str
    status: ApplicationStatus
    job_posting_id: int | None = None
    applied_at: datetime | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime
