import builtins
import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.application_status_history import ApplicationStatusHistory
from app.models.job_application import JobApplication
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.job_application_repository import JobApplicationRepository
from app.repositories.job_repository import JobRepository
from app.schemas.job_application import JobApplicationCreate, JobApplicationUpdate


class ApplicationCandidateNotFoundError(Exception):
    pass


class ApplicationJobNotFoundError(Exception):
    pass


class JobApplicationNotFoundError(Exception):
    pass


class DuplicateJobApplicationError(Exception):
    pass


class JobApplicationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateRepository(db)
        self.jobs = JobRepository(db)
        self.applications = JobApplicationRepository(db)

    def create(
        self,
        candidate_id: uuid.UUID,
        data: JobApplicationCreate,
    ) -> JobApplication:
        if self.candidates.get_by_id(candidate_id) is None:
            raise ApplicationCandidateNotFoundError()

        if self.jobs.get_by_id(data.job_id) is None:
            raise ApplicationJobNotFoundError()

        if self.applications.get_by_candidate_and_job(
            candidate_id,
            data.job_id,
        ):
            raise DuplicateJobApplicationError()

        try:
            application = self.applications.create(
                candidate_id,
                data.model_dump(),
            )

            self.db.add(
                ApplicationStatusHistory(
                    application_id=application.id,
                    previous_status=None,
                    new_status=application.status,
                    created_at=datetime.now(UTC),
                )
            )

            self.db.commit()

            result = self.applications.get_by_id(
                candidate_id,
                application.id,
            )
            if result is None:
                raise JobApplicationNotFoundError()

            return result

        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateJobApplicationError() from exc

    def get(
        self,
        candidate_id: uuid.UUID,
        application_id: uuid.UUID,
    ) -> JobApplication:
        if self.candidates.get_by_id(candidate_id) is None:
            raise ApplicationCandidateNotFoundError()

        application = self.applications.get_by_id(
            candidate_id,
            application_id,
        )
        if application is None:
            raise JobApplicationNotFoundError()

        return application

    def list(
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
        if self.candidates.get_by_id(candidate_id) is None:
            raise ApplicationCandidateNotFoundError()

        return self.applications.list_by_candidate(
            candidate_id,
            page=page,
            page_size=page_size,
            application_status=application_status,
            search=search,
            sort_by=sort_by,
            descending=descending,
        )

    def update(
        self,
        candidate_id: uuid.UUID,
        application_id: uuid.UUID,
        data: JobApplicationUpdate,
    ) -> JobApplication:
        application = self.get(candidate_id, application_id)
        changes = data.model_dump(exclude_unset=True)

        if not changes:
            return application

        application_date = changes.get(
            "application_date",
            application.application_date,
        )
        follow_up_date = changes.get(
            "follow_up_date",
            application.follow_up_date,
        )

        if follow_up_date is not None and follow_up_date < application_date:
            raise ValueError("Follow-up date cannot be earlier than application date")

        previous_status = application.status
        new_status = changes.get("status", previous_status)

        try:
            self.applications.update(application, changes)

            if new_status != previous_status:
                self.db.add(
                    ApplicationStatusHistory(
                        application_id=application.id,
                        previous_status=previous_status,
                        new_status=application.status,
                        created_at=datetime.now(UTC),
                    )
                )

            self.db.commit()

            result = self.applications.get_by_id(
                candidate_id,
                application_id,
            )
            if result is None:
                raise JobApplicationNotFoundError()

            return result

        except IntegrityError:
            self.db.rollback()
            raise

    def get_history(
        self,
        candidate_id: uuid.UUID,
        application_id: uuid.UUID,
    ) -> builtins.list[ApplicationStatusHistory]:
        self.get(candidate_id, application_id)

        statement = (
            select(ApplicationStatusHistory)
            .join(
                JobApplication,
                ApplicationStatusHistory.application_id == JobApplication.id,
            )
            .where(
                JobApplication.id == application_id,
                JobApplication.candidate_id == candidate_id,
            )
            .order_by(
                ApplicationStatusHistory.created_at.asc(),
                ApplicationStatusHistory.id.asc(),
            )
        )

        return list(self.db.scalars(statement).all())

    def delete(
        self,
        candidate_id: uuid.UUID,
        application_id: uuid.UUID,
    ) -> None:
        application = self.get(candidate_id, application_id)
        self.applications.delete(application)
        self.db.commit()
