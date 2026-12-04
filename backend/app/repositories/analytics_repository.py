import uuid
from datetime import UTC, datetime, timedelta
from typing import cast

from sqlalchemy import case, distinct, func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.models.job import Job
from app.models.job_skill import JobSkill
from app.models.skill import Skill


class AnalyticsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _base_filters(
        self,
        location: str | None,
        employment_type: str | None,
        created_after: datetime | None,
        created_before: datetime | None,
    ) -> list:
        filters: list[ColumnElement[bool]] = []

        if location:
            filters.append(Job.location.ilike(f"%{location}%"))

        if employment_type:
            filters.append(Job.employment_type.ilike(f"%{employment_type}%"))

        if created_after:
            filters.append(Job.created_at >= created_after)

        if created_before:
            filters.append(Job.created_at <= created_before)

        return filters

    def get_skill_demand(
        self,
        page: int,
        page_size: int,
        location: str | None,
        employment_type: str | None,
        created_after: datetime | None,
        created_before: datetime | None,
        sort_by: str,
        descending: bool,
    ) -> tuple[list[tuple[uuid.UUID, str, str | None, int]], int]:
        filters = self._base_filters(
            location,
            employment_type,
            created_after,
            created_before,
        )

        statement = (
            select(
                Skill.id,
                Skill.name,
                Skill.category,
                func.count(distinct(Job.id)).label("job_count"),
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .join(Job, Job.id == JobSkill.job_id)
            .where(*filters)
            .group_by(Skill.id, Skill.name, Skill.category)
        )

        subquery = statement.subquery()
        total = self.db.scalar(select(func.count()).select_from(subquery)) or 0

        if sort_by == "name":
            rows = self.db.execute(
                statement.order_by(
                    Skill.name.desc() if descending else Skill.name.asc(),
                    Skill.name.asc(),
                )
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
        else:
            job_count_expression = func.count(distinct(Job.id))
            rows = self.db.execute(
                statement.order_by(
                    job_count_expression.desc()
                    if descending
                    else job_count_expression.asc(),
                    Skill.name.asc(),
                )
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()

        return [(row[0], row[1], row[2], row[3]) for row in rows], total

    def get_category_demand(
        self,
        location: str | None,
        employment_type: str | None,
        created_after: datetime | None,
        created_before: datetime | None,
    ) -> list[tuple[str, int, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            created_after,
            created_before,
        )

        statement = (
            select(
                func.coalesce(Skill.category, "Uncategorized").label("category"),
                func.count(distinct(Skill.id)).label("skill_count"),
                func.count(distinct(Job.id)).label("job_count"),
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .join(Job, Job.id == JobSkill.job_id)
            .where(*filters)
            .group_by(Skill.category)
            .order_by(func.count(distinct(Job.id)).desc())
        )

        return cast(
            list[tuple[str, int, int]],
            self.db.execute(statement).all(),
        )

    def get_skill_statistics(
        self,
        skill_name: str,
        location: str | None,
        employment_type: str | None,
        created_after: datetime | None,
        created_before: datetime | None,
    ) -> tuple[uuid.UUID, str, str | None, int, datetime] | None:
        filters = self._base_filters(
            location,
            employment_type,
            created_after,
            created_before,
        )

        statement = (
            select(
                Skill.id,
                Skill.name,
                Skill.category,
                func.count(distinct(Job.id)).label("job_count"),
                func.min(JobSkill.created_at).label("first_seen_at"),
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .join(Job, Job.id == JobSkill.job_id)
            .where(
                Skill.normalized_name == skill_name.strip().casefold(),
                *filters,
            )
            .group_by(Skill.id, Skill.name, Skill.category)
        )

        return cast(
            tuple[uuid.UUID, str, str | None, int, datetime] | None,
            self.db.execute(statement).first(),
        )

    def get_skill_trends(
        self,
        skill_name: str,
        start_date: datetime,
        end_date: datetime,
        granularity: str,
        location: str | None,
        employment_type: str | None,
    ) -> tuple[str | None, list[tuple[datetime, int]]]:
        filters = self._base_filters(
            location=location,
            employment_type=employment_type,
            created_after=start_date,
            created_before=end_date,
        )

        period = func.date_trunc(granularity, Job.created_at).label("period")

        statement = (
            select(
                Skill.name,
                period,
                func.count(distinct(Job.id)).label("job_count"),
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .join(Job, Job.id == JobSkill.job_id)
            .where(
                Skill.normalized_name == skill_name.strip().casefold(),
                *filters,
            )
            .group_by(Skill.name, period)
            .order_by(period.asc())
        )

        rows = self.db.execute(statement).all()

        if not rows:
            return None, []

        return rows[0][0], [(row[1], row[2]) for row in rows]

    def get_job_trends(
        self,
        start_date: datetime,
        end_date: datetime,
        granularity: str,
        location: str | None,
        employment_type: str | None,
    ) -> list[tuple[datetime, int]]:
        filters = self._base_filters(
            location=location,
            employment_type=employment_type,
            created_after=start_date,
            created_before=end_date,
        )

        period = func.date_trunc(granularity, Job.created_at).label("period")

        statement = (
            select(
                period,
                func.count(Job.id).label("job_count"),
            )
            .where(*filters)
            .group_by(period)
            .order_by(period.asc())
        )

        rows = self.db.execute(statement).all()
        return [(row[0], row[1]) for row in rows]

    def get_dashboard_overview(
        self,
        location: str | None,
        employment_type: str | None,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> tuple[int, int, int]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        statement = (
            select(
                func.count(distinct(Job.id)),
                func.count(distinct(Job.company_id)),
                func.count(distinct(JobSkill.skill_id)),
            )
            .select_from(Job)
            .outerjoin(JobSkill, JobSkill.job_id == Job.id)
            .where(*filters)
        )

        row = self.db.execute(statement).one()

        return (
            int(row[0] or 0),
            int(row[1] or 0),
            int(row[2] or 0),
        )

    def get_job_activity(
        self,
        location: str | None,
        employment_type: str | None,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> tuple[int, int]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        now = datetime.now(UTC)

        last_7_days = now - timedelta(days=7)
        last_30_days = now - timedelta(days=30)

        statement = select(
            func.count(case((Job.created_at >= last_7_days, Job.id))),
            func.count(case((Job.created_at >= last_30_days, Job.id))),
        ).where(*filters)

        row = self.db.execute(statement).one()

        return int(row[0] or 0), int(row[1] or 0)

    def get_top_skills(
        self,
        location: str | None,
        employment_type: str | None,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> list[tuple[str, str | None, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        statement = (
            select(
                Skill.name,
                Skill.category,
                func.count(distinct(Job.id)).label("job_count"),
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .join(Job, Job.id == JobSkill.job_id)
            .where(*filters)
            .group_by(Skill.id, Skill.name, Skill.category)
            .order_by(
                func.count(distinct(Job.id)).desc(),
                Skill.name.asc(),
            )
            .limit(10)
        )

        rows = self.db.execute(statement).all()

        return [(row[0], row[1], row[2]) for row in rows]

    def get_top_locations(
        self,
        location: str | None,
        employment_type: str | None,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> list[tuple[str, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        statement = (
            select(
                Job.location,
                func.count(Job.id).label("job_count"),
            )
            .where(
                *filters,
                Job.location.is_not(None),
                func.trim(Job.location) != "",
            )
            .group_by(Job.location)
            .order_by(
                func.count(Job.id).desc(),
                Job.location.asc(),
            )
            .limit(10)
        )

        rows = self.db.execute(statement).all()

        return [(cast(str, location), int(count)) for location, count in rows]

    def get_employment_type_distribution(
        self,
        location: str | None,
        employment_type: str | None,
        start_date: datetime | None,
        end_date: datetime | None,
    ) -> list[tuple[str, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        employment_label = func.coalesce(
            func.nullif(func.trim(Job.employment_type), ""),
            "Unspecified",
        )

        statement = (
            select(
                employment_label.label("employment_type"),
                func.count(Job.id).label("job_count"),
            )
            .where(*filters)
            .group_by(employment_label)
            .order_by(
                func.count(Job.id).desc(),
                employment_label.asc(),
            )
        )

        rows = self.db.execute(statement).all()

        return [(row[0], row[1]) for row in rows]

    def get_job_count_between(
        self,
        start_date: datetime,
        end_date: datetime,
        location: str | None,
        employment_type: str | None,
    ) -> int:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        statement = select(func.count(Job.id)).where(*filters)

        return int(self.db.scalar(statement) or 0)

    def get_skill_demand_between(
        self,
        start_date: datetime,
        end_date: datetime,
        location: str | None,
        employment_type: str | None,
    ) -> list[tuple[str, str | None, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        statement = (
            select(
                Skill.name,
                Skill.category,
                func.count(distinct(Job.id)).label("job_count"),
            )
            .join(JobSkill, JobSkill.skill_id == Skill.id)
            .join(Job, Job.id == JobSkill.job_id)
            .where(*filters)
            .group_by(Skill.id, Skill.name, Skill.category)
            .order_by(
                func.count(distinct(Job.id)).desc(),
                Skill.name.asc(),
            )
        )

        rows = self.db.execute(statement).all()

        return [(str(name), category, int(count)) for name, category, count in rows]

    def get_location_demand_between(
        self,
        start_date: datetime,
        end_date: datetime,
        location: str | None,
        employment_type: str | None,
    ) -> list[tuple[str, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        statement = (
            select(
                Job.location,
                func.count(Job.id).label("job_count"),
            )
            .where(
                *filters,
                Job.location.is_not(None),
                func.trim(Job.location) != "",
            )
            .group_by(Job.location)
            .order_by(
                func.count(Job.id).desc(),
                Job.location.asc(),
            )
            .limit(5)
        )

        rows = self.db.execute(statement).all()

        return [(str(location_name), int(count)) for location_name, count in rows]

    def get_employment_distribution_between(
        self,
        start_date: datetime,
        end_date: datetime,
        location: str | None,
        employment_type: str | None,
    ) -> list[tuple[str, int]]:
        filters = self._base_filters(
            location,
            employment_type,
            start_date,
            end_date,
        )

        employment_label = func.coalesce(
            func.nullif(func.trim(Job.employment_type), ""),
            "Unspecified",
        )

        statement = (
            select(
                employment_label.label("employment_type"),
                func.count(Job.id).label("job_count"),
            )
            .where(*filters)
            .group_by(employment_label)
            .order_by(
                func.count(Job.id).desc(),
                employment_label.asc(),
            )
        )

        rows = self.db.execute(statement).all()

        return [
            (str(employment_type_name), int(count))
            for employment_type_name, count in rows
        ]
