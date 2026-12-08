import uuid

from sqlalchemy.orm import Session, joinedload

from app.models.candidate_learning_goal import CandidateLearningGoal


class LearningRoadmapRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_candidate(
        self,
        candidate_id: uuid.UUID,
    ) -> list[CandidateLearningGoal]:
        return (
            self.db.query(CandidateLearningGoal)
            .options(joinedload(CandidateLearningGoal.skill))
            .filter(CandidateLearningGoal.candidate_id == candidate_id)
            .order_by(
                CandidateLearningGoal.demand_percentage.desc(),
                CandidateLearningGoal.estimated_hours.asc(),
            )
            .all()
        )

    def get_by_candidate_and_skill(
        self,
        candidate_id: uuid.UUID,
        skill_id: uuid.UUID,
    ) -> CandidateLearningGoal | None:
        return (
            self.db.query(CandidateLearningGoal)
            .filter(
                CandidateLearningGoal.candidate_id == candidate_id,
                CandidateLearningGoal.skill_id == skill_id,
            )
            .first()
        )

    def get_by_candidate_and_id(
        self,
        candidate_id: uuid.UUID,
        goal_id: uuid.UUID,
    ) -> CandidateLearningGoal | None:
        return (
            self.db.query(CandidateLearningGoal)
            .options(joinedload(CandidateLearningGoal.skill))
            .filter(
                CandidateLearningGoal.candidate_id == candidate_id,
                CandidateLearningGoal.id == goal_id,
            )
            .first()
        )

    def create_or_update(
        self,
        *,
        candidate_id: uuid.UUID,
        skill_id: uuid.UUID,
        stage: str,
        estimated_hours: int,
        jobs_requiring_skill: int,
        demand_percentage: float,
        priority: str,
    ) -> CandidateLearningGoal:
        goal = self.get_by_candidate_and_skill(candidate_id, skill_id)

        if goal is None:
            goal = CandidateLearningGoal(
                candidate_id=candidate_id,
                skill_id=skill_id,
                stage=stage,
                estimated_hours=estimated_hours,
                jobs_requiring_skill=jobs_requiring_skill,
                demand_percentage=demand_percentage,
                priority=priority,
                status="planned",
            )
            self.db.add(goal)
        else:
            goal.stage = stage
            goal.estimated_hours = estimated_hours
            goal.jobs_requiring_skill = jobs_requiring_skill
            goal.demand_percentage = demand_percentage
            goal.priority = priority

        self.db.flush()
        return goal

    def update_status(
        self,
        *,
        candidate_id: uuid.UUID,
        goal_id: uuid.UUID,
        status: str,
    ) -> CandidateLearningGoal | None:
        goal = self.get_by_candidate_and_id(candidate_id, goal_id)

        if goal is None:
            return None

        goal.status = status
        self.db.flush()
        return goal
