import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.job import Job
from app.repositories.company_repository import CompanyRepository
from app.repositories.job_repository import JobRepository
from app.schemas.job import JobCreate, JobUpdate
from app.services.skill_service import SkillService


class DuplicateJobError(Exception):
    pass


class CompanyNotFoundError(Exception):
    pass


class JobNotFoundError(Exception):
    pass


class JobService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.jobs = JobRepository(db)
        self.companies = CompanyRepository(db)

    def create_job(self, data: JobCreate) -> Job:
        company = self.companies.get_by_id(data.company_id)

        if company is None:
            raise CompanyNotFoundError()

        existing = self.jobs.get_by_source_id(
            data.source,
            data.external_id,
        )

        if existing:
            raise DuplicateJobError()

        try:
            job = self.jobs.create(data)

            SkillService(self.db).extract_and_attach(job)

            self.db.commit()
            self.db.refresh(job)

            return job

        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateJobError() from exc

    def get_job(self, job_id: uuid.UUID) -> Job:
        job = self.jobs.get_by_id(job_id)

        if job is None:
            raise JobNotFoundError()

        return job

    def list_jobs(
        self,
        *,
        page: int,
        page_size: int,
        search: str | None,
        location: str | None,
        employment_type: str | None,
        company_id: uuid.UUID | None,
        sort_by: str,
        descending: bool,
    ) -> tuple[list[Job], int]:

        return self.jobs.list_jobs(
            page=page,
            page_size=page_size,
            search=search,
            location=location,
            employment_type=employment_type,
            company_id=company_id,
            sort_by=sort_by,
            descending=descending,
        )

    def update_job(
        self,
        job_id: uuid.UUID,
        data: JobUpdate,
    ) -> Job:

        job = self.get_job(job_id)

        try:
            updated_job = self.jobs.update(job, data)
            self.db.commit()
            self.db.refresh(updated_job)

            return updated_job

        except IntegrityError:
            self.db.rollback()
            raise

    def delete_job(self, job_id: uuid.UUID) -> None:
        job = self.get_job(job_id)

        self.jobs.delete(job)
        self.db.commit()
