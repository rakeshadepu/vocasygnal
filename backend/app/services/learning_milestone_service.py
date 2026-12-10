from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.candidate_learning_goal import CandidateLearningGoal
from app.models.candidate_learning_milestone import (
    CandidateLearningMilestone,
)
from app.repositories.candidate_learning_milestone_repository import (
    CandidateLearningMilestoneRepository,
)
from app.repositories.learning_roadmap_repository import (
    LearningRoadmapRepository,
)
from app.schemas.learning_milestone import (
    LearningMilestoneCreate,
    LearningMilestoneResponse,
    MilestoneStatus,
)


class LearningMilestoneService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.milestones = CandidateLearningMilestoneRepository(db)
        self.goals = LearningRoadmapRepository(db)

    def _get_candidate_goal(
        self,
        candidate_id: UUID,
        goal_id: UUID,
    ) -> CandidateLearningGoal:
        goal = self.goals.get_by_candidate_and_id(
            candidate_id,
            goal_id,
        )

        if goal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Learning goal not found for this candidate.",
            )

        return goal

    def create_milestone(
        self,
        candidate_id: UUID,
        goal_id: UUID,
        payload: LearningMilestoneCreate,
    ) -> LearningMilestoneResponse:
        self._get_candidate_goal(candidate_id, goal_id)

        title = payload.title.strip()

        if not title:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Milestone title cannot be empty.",
            )

        milestone = CandidateLearningMilestone(
            goal_id=goal_id,
            title=title,
            description=payload.description,
            estimated_hours=payload.estimated_hours,
        )

        try:
            self.milestones.create(milestone)
            self.db.commit()
            self.db.refresh(milestone)
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A milestone with this title already exists for this goal.",
            ) from None
        except Exception:
            self.db.rollback()
            raise

        return LearningMilestoneResponse.model_validate(milestone)

    def get_milestones(
        self,
        candidate_id: UUID,
        goal_id: UUID,
    ) -> list[LearningMilestoneResponse]:
        self._get_candidate_goal(candidate_id, goal_id)

        milestones = self.milestones.get_by_goal(goal_id)

        return [
            LearningMilestoneResponse.model_validate(milestone)
            for milestone in milestones
        ]

    def update_milestone_status(
        self,
        candidate_id: UUID,
        goal_id: UUID,
        milestone_id: UUID,
        new_status: MilestoneStatus,
    ) -> LearningMilestoneResponse:
        self._get_candidate_goal(candidate_id, goal_id)

        milestone = self.milestones.get_by_goal_and_id(
            goal_id,
            milestone_id,
        )

        if milestone is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Learning milestone not found for this goal.",
            )

        milestone.status = new_status
        milestone.completed_at = (
            datetime.now(UTC) if new_status == "completed" else None
        )

        try:
            self.db.commit()
            self.db.refresh(milestone)
        except Exception:
            self.db.rollback()
            raise

        return LearningMilestoneResponse.model_validate(milestone)
