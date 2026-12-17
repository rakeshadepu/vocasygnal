import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.sql import Select

from app.models.company import Company
from app.models.job import Job
from app.models.job_application import JobApplication


class JobApplicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _base_statement(self) -> Select[JobApplication]:
        return select(JobApplication).options(
            joinedload(JobApplication.job).joinedload(Job.company)
        )

    def get_by_id(
        self,
        candidate_id: uuid.UUID,
        application_id: uuid.UUID,
    ) -> JobApplication | None:
        statement = self._base_statement().where(
            JobApplication.id == application_id,
            JobApplication.candidate_id == candidate_id,
        )
        return self.db.scalars(statement).first()

    def get_by_candidate_and_job(
        self,
        candidate_id: uuid.UUID,
        job_id: uuid.UUID,
    ) -> JobApplication | None:
        statement = select(JobApplication).where(
            JobApplication.candidate_id == candidate_id,
            JobApplication.job_id == job_id,
        )
        return self.db.scalars(statement).first()

    def list_by_candidate(
        self,
        candidate_id: uuid.UUID,
        *,
        page: int,
        page_size: int,
        application_status: str | None,
        search: str | None,
        sort_by: str,
        descending: bool,
    ) -> tuple[list[JobApplication], int]:
        statement = (
            self._base_statement()
            .join(JobApplication.job)
            .join(Job.company)
            .where(JobApplication.candidate_id == candidate_id)
        )

        count_statement = (
            select(func.count(JobApplication.id))
            .join(JobApplication.job)
            .join(Job.company)
            .where(JobApplication.candidate_id == candidate_id)
        )

        if application_status:
            statement = statement.where(JobApplication.status == application_status)
            count_statement = count_statement.where(
                JobApplication.status == application_status
            )

        if search:
            term = f"%{search.strip()}%"
            search_filter = or_(
                Job.title.ilike(term),
                Company.name.ilike(term),
            )
            statement = statement.where(search_filter)
            count_statement = count_statement.where(search_filter)

        sort_columns = {
            "application_date": JobApplication.application_date,
            "updated_at": JobApplication.updated_at,
            "follow_up_date": JobApplication.follow_up_date,
            "company": Company.name,
            "job_title": Job.title,
        }

        sort_column = sort_columns[sort_by]
        ordering = sort_column.desc() if descending else sort_column.asc()

        statement = (
            statement.order_by(ordering, JobApplication.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        items = list(self.db.scalars(statement).unique().all())
        total = self.db.scalar(count_statement) or 0

        return items, total

    def create(
        self,
        candidate_id: uuid.UUID,
        data: dict[str, object],
    ) -> JobApplication:
        application = JobApplication(
            candidate_id=candidate_id,
            **data,
        )
        self.db.add(application)
        self.db.flush()
        return application

    def update(
        self,
        application: JobApplication,
        data: dict[str, object],
    ) -> JobApplication:
        for field, value in data.items():
            setattr(application, field, value)

        self.db.flush()
        return application

    def delete(self, application: JobApplication) -> None:
        self.db.delete(application)
