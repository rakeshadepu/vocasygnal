from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.candidate_learning_goal import CandidateLearningGoal
from app.models.candidate_learning_resource import CandidateLearningResource


class LearningProgressRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_candidate_goals(
        self,
        candidate_id: UUID,
    ) -> list[CandidateLearningGoal]:
        statement = (
            select(CandidateLearningGoal)
            .where(CandidateLearningGoal.candidate_id == candidate_id)
            .options(
                joinedload(CandidateLearningGoal.skill),
                selectinload(CandidateLearningGoal.resource_progress).options(
                    joinedload(CandidateLearningResource.resource)
                ),
                selectinload(CandidateLearningGoal.milestones),
            )
            .order_by(CandidateLearningGoal.created_at.desc())
        )
        return list(self.db.scalars(statement).unique().all())
