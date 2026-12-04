import uuid
from datetime import datetime
from typing import cast

from sqlalchemy import distinct, func, select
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
