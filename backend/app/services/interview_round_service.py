from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.interview_round import InterviewRound
from app.repositories.interview_round_repository import InterviewRoundRepository
from app.schemas.interview_round import (
    InterviewRoundCreate,
    InterviewRoundUpdate,
)
from app.services.job_application_service import (
    JobApplicationService,
)


class InterviewRoundNotFoundError(Exception):
    pass


class DuplicateInterviewRoundError(Exception):
    pass


class InterviewRoundService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.applications = JobApplicationService(db)
        self.interviews = InterviewRoundRepository(db)

    def create(
        self,
        candidate_id: UUID,
        application_id: UUID,
        data: InterviewRoundCreate,
    ) -> InterviewRound:
        self.applications.get(candidate_id, application_id)

        try:
            interview = self.interviews.create(
                application_id,
                data.model_dump(),
            )
            self.db.commit()
            self.db.refresh(interview)
            return interview
        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateInterviewRoundError() from exc

    def get(
        self,
        candidate_id: UUID,
        application_id: UUID,
        interview_id: UUID,
    ) -> InterviewRound:
        self.applications.get(candidate_id, application_id)

        interview = self.interviews.get_by_id(application_id, interview_id)
        if interview is None:
            raise InterviewRoundNotFoundError()

        return interview

    def list(
        self,
        candidate_id: UUID,
        application_id: UUID,
    ) -> list[InterviewRound]:
        self.applications.get(candidate_id, application_id)
        return self.interviews.list_by_application(application_id)

    def update(
        self,
        candidate_id: UUID,
        application_id: UUID,
        interview_id: UUID,
        data: InterviewRoundUpdate,
    ) -> InterviewRound:
        interview = self.get(candidate_id, application_id, interview_id)
        changes = data.model_dump(exclude_unset=True)

        if not changes:
            return interview

        required_fields = {
            "round_number",
            "title",
            "interview_type",
            "scheduled_at",
            "status",
            "outcome",
        }
        if any(
            field in changes and changes[field] is None for field in required_fields
        ):
            raise ValueError("Required interview fields cannot be null")

        try:
            self.interviews.update(interview, changes)
            self.db.commit()
            self.db.refresh(interview)
            return interview
        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateInterviewRoundError() from exc

    def delete(
        self,
        candidate_id: UUID,
        application_id: UUID,
        interview_id: UUID,
    ) -> None:
        interview = self.get(candidate_id, application_id, interview_id)
        self.interviews.delete(interview)
        self.db.commit()
