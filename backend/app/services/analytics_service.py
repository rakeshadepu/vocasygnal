import math
from datetime import UTC, datetime, timedelta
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
    MarketInsight,
    MarketInsightsResponse,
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

    def get_market_insights(
        self,
        location: str | None = None,
        employment_type: str | None = None,
        period_days: int = 30,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> MarketInsightsResponse:
        current_end = end_date or datetime.now(UTC)
        current_start = start_date or (current_end - timedelta(days=period_days))

        duration = current_end - current_start

        previous_start = current_start - duration
        previous_end = current_start - timedelta(microseconds=1)

        current_jobs = self.repository.get_job_count_between(
            current_start,
            current_end,
            location,
            employment_type,
        )

        previous_jobs = self.repository.get_job_count_between(
            previous_start,
            previous_end,
            location,
            employment_type,
        )

        current_skills = self.repository.get_skill_demand_between(
            current_start,
            current_end,
            location,
            employment_type,
        )

        previous_skills = self.repository.get_skill_demand_between(
            previous_start,
            previous_end,
            location,
            employment_type,
        )

        locations = self.repository.get_location_demand_between(
            current_start,
            current_end,
            location,
            employment_type,
        )

        employment_types = self.repository.get_employment_distribution_between(
            current_start,
            current_end,
            location,
            employment_type,
        )

        current_skill_counts = {name: count for name, _, count in current_skills}

        previous_skill_counts = {name: count for name, _, count in previous_skills}

        insights: list[MarketInsight] = []

        growing_skills: list[MarketInsight] = []
        declining_skills: list[MarketInsight] = []

        for skill_name in current_skill_counts.keys() | previous_skill_counts.keys():
            current_count = current_skill_counts.get(skill_name, 0)
            previous_count = previous_skill_counts.get(skill_name, 0)

            if current_count == 0:
                continue

            if previous_count == 0:
                growing_skills.append(
                    MarketInsight(
                        category="skill",
                        direction="new",
                        priority="medium",
                        title=f"New skill demand: {skill_name}",
                        description=(
                            f"{skill_name} appeared in {current_count} jobs "
                            "during the current period, with no demand in "
                            "the previous period."
                        ),
                        current_value=current_count,
                        previous_value=0,
                    )
                )
                continue

            change_percent = (current_count - previous_count) / previous_count * 100

            if change_percent >= 25 and current_count >= 2:
                growing_skills.append(
                    MarketInsight(
                        category="skill",
                        direction="up",
                        priority="high" if change_percent >= 50 else "medium",
                        title=f"Growing demand for {skill_name}",
                        description=(
                            f"Demand for {skill_name} increased by "
                            f"{change_percent:.1f}% compared with the "
                            "previous period."
                        ),
                        current_value=current_count,
                        previous_value=previous_count,
                        change_percent=round(change_percent, 1),
                    )
                )

            elif change_percent <= -25 and previous_count >= 2:
                declining_skills.append(
                    MarketInsight(
                        category="skill",
                        direction="down",
                        priority="high" if change_percent <= -50 else "medium",
                        title=f"Declining demand for {skill_name}",
                        description=(
                            f"Demand for {skill_name} decreased by "
                            f"{abs(change_percent):.1f}% compared with "
                            "the previous period."
                        ),
                        current_value=current_count,
                        previous_value=previous_count,
                        change_percent=round(change_percent, 1),
                    )
                )

        growing_skills.sort(
            key=lambda item: (
                item.direction != "new",
                -(item.change_percent or 0),
                item.title,
            )
        )

        declining_skills.sort(key=lambda item: item.change_percent or 0)

        insights.extend(growing_skills[:3])
        insights.extend(declining_skills[:3])

        if locations:
            top_location, location_count = locations[0]

            insights.append(
                MarketInsight(
                    category="location",
                    direction="info",
                    priority="medium",
                    title=f"{top_location} leads job demand",
                    description=(
                        f"{top_location} had the highest number of "
                        f"job listings during the current period, "
                        f"with {location_count} jobs."
                    ),
                    current_value=location_count,
                )
            )

        if employment_types:
            dominant_type, type_count = employment_types[0]

            insights.append(
                MarketInsight(
                    category="employment_type",
                    direction="info",
                    priority="low",
                    title=f"{dominant_type} is the dominant job type",
                    description=(
                        f"{dominant_type} represents the largest "
                        f"employment category, with {type_count} jobs."
                    ),
                    current_value=type_count,
                )
            )

        if previous_jobs > 0:
            job_change = (current_jobs - previous_jobs) / previous_jobs * 100

            direction: Literal["up", "down", "info"]

            if job_change >= 10:
                direction = "up"
                description = (
                    f"Job listings increased by {job_change:.1f}% "
                    "compared with the previous period."
                )
            elif job_change <= -10:
                direction = "down"
                description = (
                    f"Job listings decreased by {abs(job_change):.1f}% "
                    "compared with the previous period."
                )
            else:
                direction = "info"
                description = (
                    "Job listings remained relatively stable, "
                    f"changing by {job_change:.1f}%."
                )

            insights.append(
                MarketInsight(
                    category="market_activity",
                    direction=direction,
                    priority="high" if abs(job_change) >= 25 else "low",
                    title="Overall job-market activity",
                    description=description,
                    current_value=current_jobs,
                    previous_value=previous_jobs,
                    change_percent=round(job_change, 1),
                )
            )

        elif current_jobs > 0:
            insights.append(
                MarketInsight(
                    category="market_activity",
                    direction="new",
                    priority="medium",
                    title="New job-market activity",
                    description=(
                        f"{current_jobs} jobs were recorded in the "
                        "current period, with no jobs in the previous period."
                    ),
                    current_value=current_jobs,
                    previous_value=0,
                )
            )

        if current_jobs == 0 and previous_jobs == 0:
            summary = "No job-market data was found for the selected periods."
        elif current_jobs > previous_jobs:
            summary = (
                f"The market recorded {current_jobs} jobs in the current "
                f"period, compared with {previous_jobs} previously. "
                "Overall job activity increased."
            )
        elif current_jobs < previous_jobs:
            summary = (
                f"The market recorded {current_jobs} jobs in the current "
                f"period, compared with {previous_jobs} previously. "
                "Overall job activity decreased."
            )
        else:
            summary = (
                f"The market recorded {current_jobs} jobs in both periods. "
                "Overall job activity remained unchanged."
            )

        return MarketInsightsResponse(
            period_start=current_start,
            period_end=current_end,
            summary=summary,
            insights=insights,
        )
