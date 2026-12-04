import math
from datetime import datetime
from typing import Literal

from sqlalchemy.orm import Session

from app.repositories.analytics_repository import AnalyticsRepository
from app.schemas.analytics import (
    DashboardLocationItem,
    DashboardOverview,
    DashboardResponse,
    DashboardSkillItem,
    EmploymentTypeItem,
    JobActivity,
    JobTrendsResponse,
    SkillCategoryItem,
    SkillCategoryResponse,
    SkillDemandItem,
    SkillDemandResponse,
    SkillStatisticsResponse,
    SkillTrendsResponse,
    TrendDataPoint,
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

    def get_job_trends(
        self,
        start_date: datetime,
        end_date: datetime,
        granularity: Literal["day", "week", "month"],
        location: str | None = None,
        employment_type: str | None = None,
    ) -> JobTrendsResponse:
        rows = self.repository.get_job_trends(
            start_date=start_date,
            end_date=end_date,
            granularity=granularity,
            location=location,
            employment_type=employment_type,
        )

        items = [TrendDataPoint(period=period, count=count) for period, count in rows]

        return JobTrendsResponse(
            granularity=granularity,
            items=items,
            total=sum(item.count for item in items),
        )

    def get_skill_trends(
        self,
        skill_name: str,
        start_date: datetime,
        end_date: datetime,
        granularity: Literal["day", "week", "month"],
        location: str | None = None,
        employment_type: str | None = None,
    ) -> SkillTrendsResponse:
        name, rows = self.repository.get_skill_trends(
            skill_name=skill_name,
            start_date=start_date,
            end_date=end_date,
            granularity=granularity,
            location=location,
            employment_type=employment_type,
        )

        if name is None:
            raise SkillNotFoundError

        items = [TrendDataPoint(period=period, count=count) for period, count in rows]

        return SkillTrendsResponse(
            skill_name=name,
            granularity=granularity,
            items=items,
            total=sum(item.count for item in items),
        )

    def get_dashboard(
        self,
        location: str | None = None,
        employment_type: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> DashboardResponse:
        total_jobs, total_companies, total_skills = (
            self.repository.get_dashboard_overview(
                location=location,
                employment_type=employment_type,
                start_date=start_date,
                end_date=end_date,
            )
        )

        last_7_days, last_30_days = self.repository.get_job_activity(
            location=location,
            employment_type=employment_type,
            start_date=start_date,
            end_date=end_date,
        )

        top_skills = [
            DashboardSkillItem(
                skill_name=name,
                category=category,
                job_count=count,
            )
            for name, category, count in self.repository.get_top_skills(
                location=location,
                employment_type=employment_type,
                start_date=start_date,
                end_date=end_date,
            )
        ]

        top_locations = [
            DashboardLocationItem(
                location=location_name,
                job_count=count,
            )
            for location_name, count in self.repository.get_top_locations(
                location=location,
                employment_type=employment_type,
                start_date=start_date,
                end_date=end_date,
            )
        ]

        employment_types = [
            EmploymentTypeItem(
                employment_type=employment_type_name,
                job_count=count,
            )
            for employment_type_name, count in (
                self.repository.get_employment_type_distribution(
                    location=location,
                    employment_type=employment_type,
                    start_date=start_date,
                    end_date=end_date,
                )
            )
        ]

        return DashboardResponse(
            overview=DashboardOverview(
                total_jobs=total_jobs,
                total_companies=total_companies,
                total_skills=total_skills,
            ),
            job_activity=JobActivity(
                last_7_days=last_7_days,
                last_30_days=last_30_days,
            ),
            top_skills=top_skills,
            top_locations=top_locations,
            employment_types=employment_types,
        )
