from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.interview_round import InterviewRound


class InterviewRoundRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(
        self,
        application_id: UUID,
        interview_id: UUID,
    ) -> InterviewRound | None:
        statement = select(InterviewRound).where(
            InterviewRound.application_id == application_id,
            InterviewRound.id == interview_id,
        )
        return self.db.scalars(statement).first()

    def list_by_application(
        self,
        application_id: UUID,
    ) -> list[InterviewRound]:
        statement = (
            select(InterviewRound)
            .where(InterviewRound.application_id == application_id)
            .order_by(
                InterviewRound.scheduled_at.asc(),
                InterviewRound.round_number.asc(),
            )
        )
        return list(self.db.scalars(statement).all())

    def list_upcoming(
        self,
        application_ids: list[UUID],
        now: datetime,
    ) -> list[InterviewRound]:
        if not application_ids:
            return []

        statement = (
            select(InterviewRound)
            .where(
                InterviewRound.application_id.in_(application_ids),
                InterviewRound.status == "scheduled",
                InterviewRound.scheduled_at >= now,
            )
            .order_by(InterviewRound.scheduled_at.asc())
        )
        return list(self.db.scalars(statement).all())

    def create(
        self,
        application_id: UUID,
        data: dict[str, object],
    ) -> InterviewRound:
        interview = InterviewRound(
            application_id=application_id,
            **data,
        )
        self.db.add(interview)
        self.db.flush()
        return interview

    def update(
        self,
        interview: InterviewRound,
        data: dict[str, object],
    ) -> InterviewRound:
        for field, value in data.items():
            setattr(interview, field, value)

        self.db.flush()
        return interview

    def delete(self, interview: InterviewRound) -> None:
        self.db.delete(interview)
        self.db.flush()

    def count_by_application(self, application_id: UUID) -> int:
        statement = select(func.count(InterviewRound.id)).where(
            InterviewRound.application_id == application_id
        )
        return self.db.scalar(statement) or 0
