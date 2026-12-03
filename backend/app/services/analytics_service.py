import math
from datetime import datetime

from sqlalchemy.orm import Session

from app.repositories.analytics_repository import AnalyticsRepository
from app.schemas.analytics import (
    SkillCategoryItem,
    SkillCategoryResponse,
    SkillDemandItem,
    SkillDemandResponse,
    SkillStatisticsResponse,
)


class SkillNotFoundError(Exception):
    pass


class AnalyticsService:
    def __init__(self, db: Session) -> None:
        self.repository = AnalyticsRepository(db)

    def get_skill_demand(
        self,
        page: int = 1,
        page_size: int = 20,
        location: str | None = None,
        employment_type: str | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
        sort_by: str = "job_count",
        descending: bool = True,
    ) -> SkillDemandResponse:
        rows, total = self.repository.get_skill_demand(
            page=page,
            page_size=page_size,
            location=location,
            employment_type=employment_type,
            created_after=created_after,
            created_before=created_before,
            sort_by=sort_by,
            descending=descending,
        )

        items = [
            SkillDemandItem(
                skill_id=skill_id,
                skill_name=name,
                category=category,
                job_count=job_count,
            )
            for skill_id, name, category, job_count in rows
        ]

        return SkillDemandResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if total else 0,
        )

    def get_category_demand(
        self,
        location: str | None = None,
        employment_type: str | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
    ) -> SkillCategoryResponse:
        rows = self.repository.get_category_demand(
            location,
            employment_type,
            created_after,
            created_before,
        )

        items = [
            SkillCategoryItem(
                category=category,
                skill_count=skill_count,
                job_count=job_count,
            )
            for category, skill_count, job_count in rows
        ]

        return SkillCategoryResponse(items=items)

    def get_skill_statistics(
        self,
        skill_name: str,
        location: str | None = None,
        employment_type: str | None = None,
        created_after: datetime | None = None,
        created_before: datetime | None = None,
    ) -> SkillStatisticsResponse:
        row = self.repository.get_skill_statistics(
            skill_name,
            location,
            employment_type,
            created_after,
            created_before,
        )

        if row is None:
            raise SkillNotFoundError

        skill_id, name, category, job_count, first_seen_at = row

        return SkillStatisticsResponse(
            skill_id=skill_id,
            skill_name=name,
            category=category,
            job_count=job_count,
            first_seen_at=first_seen_at,
        )
