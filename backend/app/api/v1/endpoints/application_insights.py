import math
from datetime import date
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.application_insights import (
    ApplicationInsightsResponse,
    FollowUpListResponse,
)
from app.schemas.job_application import JobApplicationResponse
from app.services.application_insights_service import (
    ApplicationInsightsService,
    InvalidFollowUpDateRangeError,
)
from app.services.job_application_service import (
    ApplicationCandidateNotFoundError,
)

router = APIRouter(
    prefix="/candidates/{candidate_id}/application-insights",
    tags=["Application Insights"],
)


@router.get(
    "",
    response_model=ApplicationInsightsResponse,
)
def get_application_insights(
    candidate_id: UUID,
    db: Session = Depends(get_db),
) -> ApplicationInsightsResponse:
    try:
        result = ApplicationInsightsService(db).get_insights(candidate_id)
        return ApplicationInsightsResponse.model_validate(result)

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None


@router.get(
    "/follow-ups",
    response_model=FollowUpListResponse,
)
def list_application_follow_ups(
    candidate_id: UUID,
    kind: Literal["overdue", "upcoming", "all"] = Query(default="upcoming"),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    descending: bool = Query(default=False),
    db: Session = Depends(get_db),
) -> FollowUpListResponse:
    try:
        items, total = ApplicationInsightsService(db).list_follow_ups(
            candidate_id,
            kind=kind,
            start_date=start_date,
            end_date=end_date,
            page=page,
            page_size=page_size,
            descending=descending,
        )

        return FollowUpListResponse(
            items=[JobApplicationResponse.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if total else 0,
            kind=kind,
            start_date=start_date,
            end_date=end_date,
        )

    except ApplicationCandidateNotFoundError:
        raise HTTPException(404, "Candidate not found") from None
    except InvalidFollowUpDateRangeError:
        raise HTTPException(
            422,
            "start_date cannot be later than end_date",
        ) from None
