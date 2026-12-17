from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.technical_assessment import TechnicalAssessment


class TechnicalAssessmentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(
        self,
        application_id: UUID,
        assessment_id: UUID,
    ) -> TechnicalAssessment | None:
        statement = select(TechnicalAssessment).where(
            TechnicalAssessment.application_id == application_id,
            TechnicalAssessment.id == assessment_id,
        )
        return self.db.scalars(statement).first()

    def list_by_application(
        self,
        application_id: UUID,
    ) -> list[TechnicalAssessment]:
        statement = (
            select(TechnicalAssessment)
            .where(TechnicalAssessment.application_id == application_id)
            .order_by(
                TechnicalAssessment.due_at.asc().nullslast(),
                TechnicalAssessment.created_at.desc(),
            )
        )
        return list(self.db.scalars(statement).all())

    def list_upcoming(
        self,
        application_ids: list[UUID],
        now: datetime,
    ) -> list[TechnicalAssessment]:
        if not application_ids:
            return []

        statement = (
            select(TechnicalAssessment)
            .where(
                TechnicalAssessment.application_id.in_(application_ids),
                TechnicalAssessment.status.in_(["pending", "in_progress"]),
                TechnicalAssessment.due_at.is_not(None),
                TechnicalAssessment.due_at >= now,
            )
            .order_by(TechnicalAssessment.due_at.asc())
        )
        return list(self.db.scalars(statement).all())

    def create(
        self,
        application_id: UUID,
        data: dict[str, object],
    ) -> TechnicalAssessment:
        assessment = TechnicalAssessment(
            application_id=application_id,
            **data,
        )
        self.db.add(assessment)
        self.db.flush()
        return assessment

    def update(
        self,
        assessment: TechnicalAssessment,
        data: dict[str, object],
    ) -> TechnicalAssessment:
        for field, value in data.items():
            setattr(assessment, field, value)

        self.db.flush()
        return assessment

    def delete(self, assessment: TechnicalAssessment) -> None:
        self.db.delete(assessment)
        self.db.flush()
