import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.schemas.job import JobCreate, JobUpdate


class JobRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: JobCreate) -> Job:
        job = Job(
            company_id=data.company_id,
            title=data.title,
            description=data.description,
            location=data.location,
            employment_type=data.employment_type,
            source=data.source,
            external_id=data.external_id,
            source_url=str(data.source_url) if data.source_url else None,
            posted_at=data.posted_at,
        )

        self.db.add(job)
        self.db.flush()

        return job

    def get_by_id(self, job_id: uuid.UUID) -> Job | None:
        return self.db.get(Job, job_id)

    def get_by_source_id(
        self,
        source: str,
        external_id: str,
    ) -> Job | None:
        statement = select(Job).where(
            Job.source == source,
            Job.external_id == external_id,
        )

        return self.db.scalar(statement)

    def list_jobs(
        self,
        *,
        page: int,
        page_size: int,
        search: str | None = None,
        location: str | None = None,
        employment_type: str | None = None,
        company_id: uuid.UUID | None = None,
        sort_by: str = "created_at",
        descending: bool = True,
    ) -> tuple[list[Job], int]:

        statement = select(Job)

        if search:
            statement = statement.where(Job.title.ilike(f"%{search}%"))

        if location:
            statement = statement.where(Job.location.ilike(f"%{location}%"))

        if employment_type:
            statement = statement.where(Job.employment_type == employment_type)

        if company_id:
            statement = statement.where(Job.company_id == company_id)

        count_statement = select(func.count()).select_from(
            statement.order_by(None).subquery()
        )

        total = self.db.scalar(count_statement) or 0

        sort_columns = {
            "created_at": Job.created_at,
            "posted_at": Job.posted_at,
            "title": Job.title,
        }

        sort_column = sort_columns[sort_by]

        if descending:
            statement = statement.order_by(sort_column.desc())
        else:
            statement = statement.order_by(sort_column.asc())

        statement = statement.offset((page - 1) * page_size).limit(page_size)

        jobs = list(self.db.scalars(statement).all())

        return jobs, total

    def update(
        self,
        job: Job,
        data: JobUpdate,
    ) -> Job:

        update_data = data.model_dump(exclude_unset=True)

        if "source_url" in update_data:
            url = update_data["source_url"]
            update_data["source_url"] = str(url) if url else None

        for field, value in update_data.items():
            setattr(job, field, value)

        self.db.flush()

        return job

    def delete(self, job: Job) -> None:
        self.db.delete(job)
        self.db.flush()
