from uuid import UUID

from sqlalchemy.orm import Session

from app.models.technical_assessment import TechnicalAssessment
from app.repositories.technical_assessment_repository import (
    TechnicalAssessmentRepository,
)
from app.schemas.technical_assessment import (
    TechnicalAssessmentCreate,
    TechnicalAssessmentUpdate,
)
from app.services.job_application_service import JobApplicationService


class TechnicalAssessmentNotFoundError(Exception):
    pass


class TechnicalAssessmentService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.applications = JobApplicationService(db)
        self.assessments = TechnicalAssessmentRepository(db)

    def create(
        self,
        candidate_id: UUID,
        application_id: UUID,
        data: TechnicalAssessmentCreate,
    ) -> TechnicalAssessment:
        self.applications.get(candidate_id, application_id)

        assessment = self.assessments.create(
            application_id,
            data.model_dump(),
        )
        self.db.commit()
        self.db.refresh(assessment)
        return assessment

    def get(
        self,
        candidate_id: UUID,
        application_id: UUID,
        assessment_id: UUID,
    ) -> TechnicalAssessment:
        self.applications.get(candidate_id, application_id)

        assessment = self.assessments.get_by_id(
            application_id,
            assessment_id,
        )
        if assessment is None:
            raise TechnicalAssessmentNotFoundError()

        return assessment

    def list(
        self,
        candidate_id: UUID,
        application_id: UUID,
    ) -> list[TechnicalAssessment]:
        self.applications.get(candidate_id, application_id)
        return self.assessments.list_by_application(application_id)

    def update(
        self,
        candidate_id: UUID,
        application_id: UUID,
        assessment_id: UUID,
        data: TechnicalAssessmentUpdate,
    ) -> TechnicalAssessment:
        assessment = self.get(candidate_id, application_id, assessment_id)
        changes = data.model_dump(exclude_unset=True)

        if not changes:
            return assessment

        required_fields = {"title", "assessment_type", "assigned_at", "status"}
        if any(
            field in changes and changes[field] is None for field in required_fields
        ):
            raise ValueError("Required assessment fields cannot be null")

        assigned_at = changes.get("assigned_at", assessment.assigned_at)
        due_at = changes.get("due_at", assessment.due_at)
        submitted_at = changes.get("submitted_at", assessment.submitted_at)

        if assigned_at is not None and due_at is not None and due_at < assigned_at:
            raise ValueError("Due date cannot be earlier than assigned date")

        if (
            assigned_at is not None
            and submitted_at is not None
            and submitted_at < assigned_at
        ):
            raise ValueError("Submission date cannot be earlier than assigned date")

        self.assessments.update(assessment, changes)
        self.db.commit()
        self.db.refresh(assessment)
        return assessment

    def delete(
        self,
        candidate_id: UUID,
        application_id: UUID,
        assessment_id: UUID,
    ) -> None:
        assessment = self.get(candidate_id, application_id, assessment_id)
        self.assessments.delete(assessment)
        self.db.commit()
