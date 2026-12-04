from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.analytics import (
    DashboardResponse,
    JobTrendsResponse,
    MarketInsightsResponse,
    SkillCategoryResponse,
    SkillDemandResponse,
    SkillStatisticsResponse,
    SkillTrendsResponse,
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


@router.get("/jobs/trends", response_model=JobTrendsResponse)
def get_job_trends(
    start_date: datetime,
    end_date: datetime,
    granularity: Literal["day", "week", "month"] = Query(default="week"),
    location: str | None = None,
    employment_type: str | None = None,
    db: Session = Depends(get_db),
) -> JobTrendsResponse:
    if start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be before or equal to end_date",
        )

    service = AnalyticsService(db)

    return service.get_job_trends(
        start_date=start_date,
        end_date=end_date,
        granularity=granularity,
        location=location,
        employment_type=employment_type,
    )


@router.get(
    "/skills/{skill_name}/trends",
    response_model=SkillTrendsResponse,
)
def get_skill_trends(
    skill_name: str,
    start_date: datetime,
    end_date: datetime,
    granularity: Literal["day", "week", "month"] = Query(default="week"),
    location: str | None = None,
    employment_type: str | None = None,
    db: Session = Depends(get_db),
) -> SkillTrendsResponse:
    if start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be before or equal to end_date",
        )

    service = AnalyticsService(db)

    try:
        return service.get_skill_trends(
            skill_name=skill_name,
            start_date=start_date,
            end_date=end_date,
            granularity=granularity,
            location=location,
            employment_type=employment_type,
        )
    except SkillNotFoundError:
        raise HTTPException(
            status_code=404,
            detail=f"Skill '{skill_name}' not found",
        ) from None


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    location: str | None = None,
    employment_type: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
) -> DashboardResponse:
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be before or equal to end_date",
        )

    return AnalyticsService(db).get_dashboard(
        location=location,
        employment_type=employment_type,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/insights", response_model=MarketInsightsResponse)
def get_market_insights(
    location: str | None = None,
    employment_type: str | None = None,
    period_days: int = Query(default=30, ge=7, le=90),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db),
) -> MarketInsightsResponse:
    if (start_date is None) != (end_date is None):
        raise HTTPException(
            status_code=422,
            detail="start_date and end_date must be provided together",
        )

    if start_date and end_date and start_date >= end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be before end_date",
        )

    return AnalyticsService(db).get_market_insights(
        location=location,
        employment_type=employment_type,
        period_days=period_days,
        start_date=start_date,
        end_date=end_date,
    )
