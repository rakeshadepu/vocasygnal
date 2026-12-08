import uuid

from sqlalchemy.orm import Session

from app.models.candidate_learning_goal import CandidateLearningGoal
from app.repositories.learning_roadmap_repository import (
    LearningRoadmapRepository,
)
from app.repositories.skill_repository import SkillRepository
from app.schemas.learning_roadmap import (
    LearningGoalResponse,
    LearningRoadmapResponse,
)
from app.services.candidate_service import (
    CandidateService,
)
from app.services.recommendation_service import (
    JobRecommendationService,
    NoRecognizedCandidateSkillsError,
)


class LearningGoalNotFoundError(Exception):
    pass


class LearningRoadmapService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateService(db)
        self.skills = SkillRepository(db)
        self.goals = LearningRoadmapRepository(db)
        self.recommendations = JobRecommendationService(db)

    @staticmethod
    def _estimate_learning_hours(category: str | None) -> int:
        estimates = {
            "programming": 40,
            "data": 35,
            "database": 25,
            "cloud": 35,
            "devops": 35,
            "web": 30,
        }

        if category is None:
            return 30

        normalized_category = category.casefold()

        for key, hours in estimates.items():
            if key in normalized_category:
                return hours

        return 30

    @staticmethod
    def _assign_stage(index: int, total: int) -> str:
        if total <= 1 or index < max(1, (total + 2) // 3):
            return "foundation"

        if index < max(2, (2 * total + 2) // 3):
            return "intermediate"

        return "advanced"

    @staticmethod
    def _build_response(
        candidate_id: uuid.UUID,
        goals: list[CandidateLearningGoal],
    ) -> LearningRoadmapResponse:
        items = [LearningGoalResponse.model_validate(goal) for goal in goals]

        completed = sum(goal.status == "completed" for goal in goals)
        in_progress = sum(goal.status == "in_progress" for goal in goals)
        planned = sum(goal.status == "planned" for goal in goals)

        return LearningRoadmapResponse(
            candidate_id=candidate_id,
            total_goals=len(goals),
            completed_goals=completed,
            in_progress_goals=in_progress,
            planned_goals=planned,
            total_estimated_hours=sum(goal.estimated_hours for goal in goals),
            goals=items,
        )

    def generate_roadmap(
        self,
        *,
        candidate_id: uuid.UUID,
        location: str | None = None,
        employment_type: str | None = None,
        min_match: float = 0,
    ) -> LearningRoadmapResponse:
        candidate = self.candidates.get_candidate(candidate_id)

        if not candidate.skills:
            raise NoRecognizedCandidateSkillsError()

        skill_gaps = self.recommendations.analyze_candidate_skill_gaps(
            candidate_id=candidate_id,
            candidate_skills=candidate.skills,
            location=location,
            employment_type=employment_type,
            min_match=min_match,
        )

        normalized_names = [
            item.skill_name.strip().casefold() for item in skill_gaps.skill_gaps
        ]

        catalog_skills = self.skills.get_by_normalized_names(normalized_names)

        skills_by_name = {skill.normalized_name: skill for skill in catalog_skills}

        ordered_gaps = [
            gap
            for gap in skill_gaps.skill_gaps
            if gap.skill_name.strip().casefold() in skills_by_name
        ]

        try:
            total = len(ordered_gaps)

            for index, gap in enumerate(ordered_gaps):
                skill = skills_by_name[gap.skill_name.strip().casefold()]

                self.goals.create_or_update(
                    candidate_id=candidate_id,
                    skill_id=skill.id,
                    stage=self._assign_stage(index, total),
                    estimated_hours=self._estimate_learning_hours(skill.category),
                    jobs_requiring_skill=gap.jobs_requiring_skill,
                    demand_percentage=gap.demand_percentage,
                    priority=gap.priority,
                )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return self.get_roadmap(candidate_id)

    def get_roadmap(
        self,
        candidate_id: uuid.UUID,
    ) -> LearningRoadmapResponse:
        self.candidates.get_candidate(candidate_id)

        goals = self.goals.get_by_candidate(candidate_id)

        return self._build_response(candidate_id, goals)

    def update_goal_status(
        self,
        *,
        candidate_id: uuid.UUID,
        goal_id: uuid.UUID,
        status: str,
    ) -> LearningGoalResponse:
        self.candidates.get_candidate(candidate_id)

        try:
            goal = self.goals.update_status(
                candidate_id=candidate_id,
                goal_id=goal_id,
                status=status,
            )

            if goal is None:
                raise LearningGoalNotFoundError()

            self.db.commit()
            self.db.refresh(goal)

            return LearningGoalResponse.model_validate(goal)

        except Exception:
            self.db.rollback()
            raise
