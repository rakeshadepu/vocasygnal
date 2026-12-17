from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.sql import Select

from app.models.job import Job
from app.models.job_application import JobApplication

CLOSED_STATUSES = ("rejected", "withdrawn")


class ApplicationInsightsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_status_counts(self, candidate_id: UUID) -> dict[str, int]:
        statement = (
            select(
                JobApplication.status,
                func.count(JobApplication.id),
            )
            .where(JobApplication.candidate_id == candidate_id)
            .group_by(JobApplication.status)
        )

        results = self.db.execute(statement).all()

        counts = {
            "applied": 0,
            "assessment": 0,
            "interview": 0,
            "offer": 0,
            "rejected": 0,
            "withdrawn": 0,
        }

        for application_status, count in results:
            counts[application_status] = count

        return counts

    def count_applications(self, candidate_id: UUID) -> int:
        statement = select(func.count(JobApplication.id)).where(
            JobApplication.candidate_id == candidate_id
        )
        return self.db.scalar(statement) or 0

    def count_follow_ups(
        self,
        candidate_id: UUID,
        *,
        start_date: date,
        end_date: date,
    ) -> int:
        statement = select(func.count(JobApplication.id)).where(
            JobApplication.candidate_id == candidate_id,
            JobApplication.follow_up_date >= start_date,
            JobApplication.follow_up_date <= end_date,
            JobApplication.status.notin_(CLOSED_STATUSES),
        )
        return self.db.scalar(statement) or 0

    def list_follow_ups(
        self,
        candidate_id: UUID,
        *,
        kind: str,
        today: date,
        start_date: date | None,
        end_date: date | None,
        page: int,
        page_size: int,
        descending: bool,
    ) -> tuple[list[JobApplication], int]:
        statement: Select[JobApplication] = (
            select(JobApplication)
            .join(JobApplication.job)
            .join(Job.company)
            .options(joinedload(JobApplication.job).joinedload(Job.company))
            .where(
                JobApplication.candidate_id == candidate_id,
                JobApplication.follow_up_date.is_not(None),
                JobApplication.status.notin_(CLOSED_STATUSES),
            )
        )

        if kind == "overdue":
            statement = statement.where(JobApplication.follow_up_date < today)
        elif kind == "upcoming":
            statement = statement.where(
                JobApplication.follow_up_date >= today,
                JobApplication.follow_up_date <= today + timedelta(days=7),
            )

        if start_date is not None:
            statement = statement.where(JobApplication.follow_up_date >= start_date)

        if end_date is not None:
            statement = statement.where(JobApplication.follow_up_date <= end_date)

        count_statement = select(func.count()).select_from(
            statement.order_by(None).subquery()
        )
        total = self.db.scalar(count_statement) or 0

        ordering = (
            JobApplication.follow_up_date.desc()
            if descending
            else JobApplication.follow_up_date.asc()
        )

        statement = (
            statement.order_by(
                ordering,
                JobApplication.created_at.desc(),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        items = list(self.db.scalars(statement).unique().all())
        total = self.db.scalar(count_statement) or 0

        return items, total
