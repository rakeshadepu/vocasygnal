from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.candidate_learning_milestone import (
    CandidateLearningMilestone,
)


class CandidateLearningMilestoneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        milestone: CandidateLearningMilestone,
    ) -> CandidateLearningMilestone:
        self.db.add(milestone)
        self.db.flush()
        self.db.refresh(milestone)
        return milestone

    def get_by_goal(
        self,
        goal_id: UUID,
    ) -> list[CandidateLearningMilestone]:
        statement = (
            select(CandidateLearningMilestone)
            .where(CandidateLearningMilestone.goal_id == goal_id)
            .order_by(
                CandidateLearningMilestone.created_at.asc(),
                CandidateLearningMilestone.id.asc(),
            )
        )
        return list(self.db.scalars(statement).all())

    def get_by_goal_and_id(
        self,
        goal_id: UUID,
        milestone_id: UUID,
    ) -> CandidateLearningMilestone | None:
        statement = select(CandidateLearningMilestone).where(
            CandidateLearningMilestone.goal_id == goal_id,
            CandidateLearningMilestone.id == milestone_id,
        )
        return self.db.scalar(statement)

    def update_status(
        self,
        milestone: CandidateLearningMilestone,
        status: str,
    ) -> CandidateLearningMilestone:
        milestone.status = status
        self.db.flush()
        return milestone
