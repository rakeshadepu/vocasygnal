from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.candidate_learning_resource import CandidateLearningResource


class CandidateLearningResourceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_goal_and_resource(
        self,
        goal_id: UUID,
        resource_id: UUID,
    ) -> CandidateLearningResource | None:
        statement = select(CandidateLearningResource).where(
            CandidateLearningResource.goal_id == goal_id,
            CandidateLearningResource.resource_id == resource_id,
        )
        return self.db.scalar(statement)

    def get_by_goal(
        self,
        goal_id: UUID,
    ) -> list[CandidateLearningResource]:
        statement = (
            select(CandidateLearningResource)
            .where(CandidateLearningResource.goal_id == goal_id)
            .order_by(CandidateLearningResource.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def create(
        self,
        progress: CandidateLearningResource,
    ) -> CandidateLearningResource:
        self.db.add(progress)
        self.db.flush()
        self.db.refresh(progress)
        return progress

    def update_status(
        self,
        progress: CandidateLearningResource,
        status: str,
    ) -> CandidateLearningResource:
        progress.status = status
        self.db.flush()
        self.db.refresh(progress)
        return progress
