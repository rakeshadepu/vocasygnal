import math
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.application_status_history import (
    ApplicationStatusHistoryListResponse,
    ApplicationStatusHistoryResponse,
)
from app.schemas.job_application import (
    ApplicationStatus,
    JobApplicationCreate,
    JobApplicationListResponse,
    JobApplicationResponse,
    JobApplicationUpdate,
)
from app.services.job_application_service import (
    ApplicationCandidateNotFoundError,
    ApplicationJobNotFoundError,
    DuplicateJobApplicationError,
    JobApplicationNotFoundError,
    JobApplicationService,
)

router = APIRouter(
    prefix="/candidates/{candidate_id}/applications",
    tags=["Job Applications"],
)


@router.post(
    "",
    response_model=JobApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    candidate_id: UUID,
    data: JobApplicationCreate,
    db: Session = Depends(get_db),
) -> JobApplicationResponse:
    try:
        result = JobApplicationService(db).create(candidate_id, data)
        return JobApplicationResponse.model_validate(result)

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None
    except ApplicationJobNotFoundError:
        raise HTTPException(404, "Job not found") from None
    except DuplicateJobApplicationError:
        raise HTTPException(
            409,
            "An application for this job already exists",
        ) from None


@router.get(
    "",
    response_model=JobApplicationListResponse,
)
def list_applications(
    candidate_id: UUID,
    application_status: ApplicationStatus | None = Query(
        default=None,
        alias="status",
    ),
    search: str | None = Query(default=None, max_length=255),
    sort_by: Literal[
        "application_date",
        "updated_at",
        "follow_up_date",
        "company",
        "job_title",
    ] = Query(default="application_date"),
    descending: bool = Query(default=True),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> JobApplicationListResponse:
    try:
        items, total = JobApplicationService(db).list(
            candidate_id,
            page=page,
            page_size=page_size,
            application_status=application_status,
            search=search,
            sort_by=sort_by,
            descending=descending,
        )

        return JobApplicationListResponse(
            items=[JobApplicationResponse.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if total else 0,
        )

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None


@router.get(
    "/{application_id}",
    response_model=JobApplicationResponse,
)
def get_application(
    candidate_id: UUID,
    application_id: UUID,
    db: Session = Depends(get_db),
) -> JobApplicationResponse:
    try:
        result = JobApplicationService(db).get(
            candidate_id,
            application_id,
        )
        return JobApplicationResponse.model_validate(result)

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None
    except JobApplicationNotFoundError:
        raise HTTPException(404, "Application not found") from None


@router.patch(
    "/{application_id}",
    response_model=JobApplicationResponse,
)
def update_application(
    candidate_id: UUID,
    application_id: UUID,
    data: JobApplicationUpdate,
    db: Session = Depends(get_db),
) -> JobApplicationResponse:
    try:
        result = JobApplicationService(db).update(
            candidate_id,
            application_id,
            data,
        )
        return JobApplicationResponse.model_validate(result)

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None
    except JobApplicationNotFoundError:
        raise HTTPException(404, "Application not found") from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_application(
    candidate_id: UUID,
    application_id: UUID,
    db: Session = Depends(get_db),
) -> None:
    try:
        JobApplicationService(db).delete(
            candidate_id,
            application_id,
        )

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None
    except JobApplicationNotFoundError:
        raise HTTPException(404, "Application not found") from None


@router.get(
    "/{application_id}/history",
    response_model=ApplicationStatusHistoryListResponse,
)
def get_application_history(
    candidate_id: UUID,
    application_id: UUID,
    db: Session = Depends(get_db),
) -> ApplicationStatusHistoryListResponse:
    try:
        items = JobApplicationService(db).get_history(
            candidate_id,
            application_id,
        )

        return ApplicationStatusHistoryListResponse(
            items=[
                ApplicationStatusHistoryResponse.model_validate(item) for item in items
            ],
            total=len(items),
        )

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None
    except JobApplicationNotFoundError:
        raise HTTPException(404, "Application not found") from None
