import math
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.job import (
    JobCreate,
    JobListResponse,
    JobRecommendationRequest,
    JobRecommendationResponse,
    JobResponse,
    JobUpdate,
)
from app.services.job_service import (
    CompanyNotFoundError,
    DuplicateJobError,
    JobNotFoundError,
    JobService,
)
from app.services.recommendation_service import (
    JobRecommendationService,
    NoRecognizedCandidateSkillsError,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_job(
    data: JobCreate,
    db: Session = Depends(get_db),
) -> JobResponse:

    try:
        job = JobService(db).create_job(data)
        return JobResponse.model_validate(job)

    except CompanyNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Company not found",
        ) from None

    except DuplicateJobError:
        raise HTTPException(
            status_code=409,
            detail="Job already exists",
        ) from None


@router.get(
    "",
    response_model=JobListResponse,
)
def list_jobs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    location: str | None = None,
    employment_type: str | None = None,
    company_id: uuid.UUID | None = None,
    sort_by: str = Query(
        default="created_at",
        pattern="^(created_at|posted_at|title)$",
    ),
    descending: bool = True,
    db: Session = Depends(get_db),
) -> JobListResponse:

    jobs, total = JobService(db).list_jobs(
        page=page,
        page_size=page_size,
        search=search,
        location=location,
        employment_type=employment_type,
        company_id=company_id,
        sort_by=sort_by,
        descending=descending,
    )

    return JobListResponse(
        items=[JobResponse.model_validate(job) for job in jobs],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size),
    )


@router.post(
    "/recommendations",
    response_model=JobRecommendationResponse,
)
def recommend_jobs(
    data: JobRecommendationRequest,
    db: Session = Depends(get_db),
) -> JobRecommendationResponse:
    try:
        return JobRecommendationService(db).recommend_jobs(data)

    except NoRecognizedCandidateSkillsError:
        raise HTTPException(
            status_code=422,
            detail=(
                "No recognized skills found. Please provide skills "
                "from the supported skill catalog."
            ),
        ) from None


@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
def get_job(
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> JobResponse:

    try:
        job = JobService(db).get_job(job_id)
        return JobResponse.model_validate(job)

    except JobNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        ) from None


@router.patch(
    "/{job_id}",
    response_model=JobResponse,
)
def update_job(
    job_id: uuid.UUID,
    data: JobUpdate,
    db: Session = Depends(get_db),
) -> JobResponse:

    try:
        job = JobService(db).update_job(job_id, data)
        return JobResponse.model_validate(job)

    except JobNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        ) from None


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_job(
    job_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> None:

    try:
        JobService(db).delete_job(job_id)

    except JobNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        ) from None
