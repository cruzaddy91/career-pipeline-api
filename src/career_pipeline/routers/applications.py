"""CRUD endpoints for tracked applications.

These endpoints are defined with plain ``def`` (not ``async def``). FastAPI runs sync
endpoints in a threadpool, so the blocking SQLAlchemy calls never block the event loop.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from career_pipeline.db import get_db
from career_pipeline.models import Application
from career_pipeline.schemas import ApplicationCreate, ApplicationRead, ApplicationUpdate

router = APIRouter(prefix="/applications", tags=["applications"])

# The modern FastAPI dependency style: declare the dependency once as a reusable type alias
# instead of calling Depends() in each default argument.
DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreate, db: DbSession) -> Application:
    """Create a tracked application."""

    application = Application(
        company=payload.company,
        role_title=payload.role_title,
        status=payload.status.value,
        job_posting_id=payload.job_posting_id,
        applied_at=payload.applied_at,
        notes=payload.notes,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("", response_model=list[ApplicationRead])
def list_applications(db: DbSession) -> list[Application]:
    """List all tracked applications, newest first."""

    stmt = select(Application).order_by(Application.created_at.desc())
    return list(db.scalars(stmt).all())


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(application_id: int, db: DbSession) -> Application:
    """Fetch a single application or return 404."""

    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return application


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: int, payload: ApplicationUpdate, db: DbSession
) -> Application:
    """Partially update an application (for example, advance its pipeline status)."""

    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")

    # Only apply fields the client actually sent.
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] is not None:
        data["status"] = data["status"].value
    for field, value in data.items():
        setattr(application, field, value)

    db.commit()
    db.refresh(application)
    return application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: int, db: DbSession) -> None:
    """Delete a tracked application."""

    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    db.delete(application)
    db.commit()
