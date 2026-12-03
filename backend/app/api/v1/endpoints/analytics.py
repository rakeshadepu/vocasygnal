from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.analytics import (
    SkillCategoryResponse,
    SkillDemandResponse,
    SkillStatisticsResponse,
)
from app.services.analytics_service import (
    AnalyticsService,
    SkillNotFoundError,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/skills", response_model=SkillDemandResponse)
def get_skill_demand(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    location: str | None = None,
    employment_type: str | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    sort_by: str = Query(
        default="job_count",
        pattern="^(job_count|name)$",
    ),
    descending: bool = True,
    db: Session = Depends(get_db),
) -> SkillDemandResponse:
    if created_after and created_before and created_after > created_before:
        raise HTTPException(
            status_code=422,
            detail="created_after must be before or equal to created_before",
        )

    return AnalyticsService(db).get_skill_demand(
        page=page,
        page_size=page_size,
        location=location,
        employment_type=employment_type,
        created_after=created_after,
        created_before=created_before,
        sort_by=sort_by,
        descending=descending,
    )


@router.get(
    "/skills/categories",
    response_model=SkillCategoryResponse,
)
def get_skill_categories(
    location: str | None = None,
    employment_type: str | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    db: Session = Depends(get_db),
) -> SkillCategoryResponse:
    if created_after and created_before and created_after > created_before:
        raise HTTPException(
            status_code=422,
            detail="created_after must be before or equal to created_before",
        )

    return AnalyticsService(db).get_category_demand(
        location=location,
        employment_type=employment_type,
        created_after=created_after,
        created_before=created_before,
    )


@router.get(
    "/skills/{skill_name}",
    response_model=SkillStatisticsResponse,
)
def get_skill_statistics(
    skill_name: str,
    location: str | None = None,
    employment_type: str | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    db: Session = Depends(get_db),
) -> SkillStatisticsResponse:
    if created_after and created_before and created_after > created_before:
        raise HTTPException(
            status_code=422,
            detail="created_after must be before or equal to created_before",
        )

    try:
        return AnalyticsService(db).get_skill_statistics(
            skill_name=skill_name,
            location=location,
            employment_type=employment_type,
            created_after=created_after,
            created_before=created_before,
        )
    except SkillNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Skill not found",
        ) from None
