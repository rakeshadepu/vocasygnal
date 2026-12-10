import uuid

from sqlalchemy.orm import Session

from app.models.candidate_learning_goal import CandidateLearningGoal
from app.repositories.learning_roadmap_repository import (
    LearningRoadmapRepository,
)
from app.repositories.skill_prerequisite_repository import (
    SkillPrerequisiteRepository,
)
from app.repositories.skill_repository import SkillRepository
from app.schemas.learning_roadmap import (
    LearningGoalResponse,
    LearningRoadmapResponse,
)
from app.services.candidate_service import CandidateService
from app.services.recommendation_service import (
    JobRecommendationService,
    NoRecognizedCandidateSkillsError,
)


class LearningGoalNotFoundError(Exception):
    pass


class LearningGoalIncompleteMilestonesError(Exception):
    pass


class LearningRoadmapService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateService(db)
        self.skills = SkillRepository(db)
        self.goals = LearningRoadmapRepository(db)
        self.prerequisites = SkillPrerequisiteRepository(db)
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
    def _stage_for_depth(depth: int) -> str:
        if depth == 0:
            return "foundation"
        if depth == 1:
            return "intermediate"
        return "advanced"

    @staticmethod
    def _goal_sort_key(goal: CandidateLearningGoal) -> tuple:
        status_order = {
            "in_progress": 0,
            "planned": 1,
            "completed": 2,
        }

        return (
            status_order.get(goal.status, 3),
            -goal.demand_percentage,
            goal.estimated_hours,
            goal.skill.name.casefold(),
        )

    @staticmethod
    def _build_goal_response(
        goal: CandidateLearningGoal,
        updates: dict | None = None,
    ) -> LearningGoalResponse:
        milestones = goal.milestones
        total = len(milestones)
        completed = sum(milestone.status == "completed" for milestone in milestones)

        progress = round(completed / total * 100, 2) if total else 0.0

        response_updates = {
            "total_milestones": total,
            "completed_milestones": completed,
            "milestone_completion_percentage": progress,
        }

        if updates:
            response_updates.update(updates)

        return LearningGoalResponse.model_validate(goal).model_copy(
            update=response_updates,
        )

    @classmethod
    def _order_goals(
        cls,
        goals: list[CandidateLearningGoal],
        prerequisite_relationships: list,
    ) -> tuple[list[CandidateLearningGoal], dict[uuid.UUID, int]]:
        goals_by_id = {goal.skill_id: goal for goal in goals}
        goal_ids = set(goals_by_id)

        indegree = {skill_id: 0 for skill_id in goal_ids}
        dependents: dict[uuid.UUID, list[uuid.UUID]] = {
            skill_id: [] for skill_id in goal_ids
        }

        for relationship in prerequisite_relationships:
            skill_id = relationship.skill_id
            prerequisite_id = relationship.prerequisite_skill_id

            if skill_id not in goal_ids or prerequisite_id not in goal_ids:
                continue

            dependents[prerequisite_id].append(skill_id)
            indegree[skill_id] += 1

        ready = [skill_id for skill_id, degree in indegree.items() if degree == 0]
        ready.sort(key=lambda skill_id: cls._goal_sort_key(goals_by_id[skill_id]))

        ordered: list[CandidateLearningGoal] = []
        depths = {skill_id: 0 for skill_id in goal_ids}

        while ready:
            skill_id = ready.pop(0)
            ordered.append(goals_by_id[skill_id])

            for dependent_id in dependents[skill_id]:
                depths[dependent_id] = max(
                    depths[dependent_id],
                    depths[skill_id] + 1,
                )

                indegree[dependent_id] -= 1

                if indegree[dependent_id] == 0:
                    ready.append(dependent_id)
                    ready.sort(key=lambda item: cls._goal_sort_key(goals_by_id[item]))

        # Defensive fallback. Prerequisite creation already prevents cycles.
        if len(ordered) != len(goals):
            ordered_ids = {goal.skill_id for goal in ordered}
            remaining = [goal for goal in goals if goal.skill_id not in ordered_ids]
            remaining.sort(key=cls._goal_sort_key)
            ordered.extend(remaining)

        return ordered, depths

    @staticmethod
    def _build_response(
        candidate_id: uuid.UUID,
        goals: list[CandidateLearningGoal],
        candidate_skill_ids: set[uuid.UUID],
        relationships: list,
    ) -> LearningRoadmapResponse:
        completed_skill_ids = {
            goal.skill_id for goal in goals if goal.status == "completed"
        }

        satisfied_skill_ids = candidate_skill_ids | completed_skill_ids

        items: list[LearningGoalResponse] = []

        for goal in goals:
            required = [
                relationship.prerequisite_skill
                for relationship in relationships
                if relationship.skill_id == goal.skill_id
            ]

            prerequisite_names = sorted(skill.name for skill in required)

            missing_names = sorted(
                skill.name for skill in required if skill.id not in satisfied_skill_ids
            )

            is_blocked = bool(missing_names) and goal.status != "completed"

            item = LearningRoadmapService._build_goal_response(
                goal,
                updates={
                    "prerequisites": prerequisite_names,
                    "missing_prerequisites": missing_names,
                    "is_ready": not missing_names or goal.status == "completed",
                    "is_blocked": is_blocked,
                },
            )

            items.append(item)

        completed = [goal for goal in goals if goal.status == "completed"]
        in_progress = [goal for goal in goals if goal.status == "in_progress"]
        planned = [goal for goal in goals if goal.status == "planned"]

        total_goals = len(goals)
        completed_goals = len(completed)

        total_hours = sum(goal.estimated_hours for goal in goals)
        completed_hours = sum(goal.estimated_hours for goal in completed)

        remaining_hours = total_hours - completed_hours

        completion_percentage = (
            round(completed_goals / total_goals * 100, 2) if total_goals else 0.0
        )

        ready_goals = sum(
            not item.is_blocked and item.status != "completed" for item in items
        )

        blocked_goals = sum(item.is_blocked for item in items)

        return LearningRoadmapResponse(
            candidate_id=candidate_id,
            total_goals=total_goals,
            completed_goals=completed_goals,
            in_progress_goals=len(in_progress),
            planned_goals=len(planned),
            total_estimated_hours=total_hours,
            completed_estimated_hours=completed_hours,
            remaining_estimated_hours=remaining_hours,
            completion_percentage=completion_percentage,
            ready_goals=ready_goals,
            blocked_goals=blocked_goals,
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

        relationships = self.prerequisites.get_all()

        prerequisite_ids_by_skill: dict[uuid.UUID, set[uuid.UUID]] = {}
        prerequisite_skills_by_id = {}

        for relationship in relationships:
            prerequisite_ids_by_skill.setdefault(
                relationship.skill_id,
                set(),
            ).add(relationship.prerequisite_skill_id)

            prerequisite_skills_by_id[relationship.prerequisite_skill_id] = (
                relationship.prerequisite_skill
            )

        candidate_skill_ids = {
            candidate_skill.skill_id for candidate_skill in candidate.skills
        }

        existing_goals = self.goals.get_by_candidate(candidate_id)

        completed_skill_ids = {
            goal.skill_id for goal in existing_goals if goal.status == "completed"
        }

        satisfied_skill_ids = candidate_skill_ids | completed_skill_ids

        target_skill_ids = {
            skills_by_name[gap.skill_name.strip().casefold()].id for gap in ordered_gaps
        }

        # Find every prerequisite needed by the target skills.
        required_prerequisite_ids: set[uuid.UUID] = set()
        visited: set[uuid.UUID] = set()
        pending = list(target_skill_ids)

        while pending:
            current_skill_id = pending.pop()

            if current_skill_id in visited:
                continue

            visited.add(current_skill_id)

            for prerequisite_id in prerequisite_ids_by_skill.get(
                current_skill_id,
                set(),
            ):
                if prerequisite_id in satisfied_skill_ids:
                    continue

                required_prerequisite_ids.add(prerequisite_id)
                pending.append(prerequisite_id)

        try:
            # Create or update normal market-demand goals.
            for gap in ordered_gaps:
                skill = skills_by_name[gap.skill_name.strip().casefold()]

                self.goals.create_or_update(
                    candidate_id=candidate_id,
                    skill_id=skill.id,
                    stage="foundation",
                    estimated_hours=self._estimate_learning_hours(skill.category),
                    jobs_requiring_skill=gap.jobs_requiring_skill,
                    demand_percentage=gap.demand_percentage,
                    priority=gap.priority,
                )

            # Add missing prerequisite goals that are not already satisfied.
            for prerequisite_id in required_prerequisite_ids:
                skill = prerequisite_skills_by_id[prerequisite_id]

                self.goals.create_or_update(
                    candidate_id=candidate_id,
                    skill_id=prerequisite_id,
                    stage="foundation",
                    estimated_hours=self._estimate_learning_hours(skill.category),
                    jobs_requiring_skill=0,
                    demand_percentage=0.0,
                    priority="high",
                )

            # Calculate dependency order and assign stages.
            goals = self.goals.get_by_candidate(candidate_id)
            ordered_goals, depths = self._order_goals(
                goals,
                relationships,
            )

            for goal in ordered_goals:
                goal.stage = self._stage_for_depth(depths.get(goal.skill_id, 0))

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return self.get_roadmap(candidate_id)

    def get_roadmap(
        self,
        candidate_id: uuid.UUID,
    ) -> LearningRoadmapResponse:
        candidate = self.candidates.get_candidate(candidate_id)

        goals = self.goals.get_by_candidate(candidate_id)
        relationships = self.prerequisites.get_all()

        ordered_goals, _ = self._order_goals(goals, relationships)

        candidate_skill_ids = {
            candidate_skill.skill_id for candidate_skill in candidate.skills
        }

        return self._build_response(
            candidate_id,
            ordered_goals,
            candidate_skill_ids,
            relationships,
        )

    def update_goal_status(
        self,
        *,
        candidate_id: uuid.UUID,
        goal_id: uuid.UUID,
        status: str,
    ) -> LearningGoalResponse:
        self.candidates.get_candidate(candidate_id)

        try:
            existing_goal = self.goals.get_by_candidate_and_id(
                candidate_id,
                goal_id,
            )

            if existing_goal is None:
                raise LearningGoalNotFoundError()

            if status == "completed" and any(
                milestone.status != "completed"
                for milestone in existing_goal.milestones
            ):
                raise LearningGoalIncompleteMilestonesError()

            goal = self.goals.update_status(
                candidate_id=candidate_id,
                goal_id=goal_id,
                status=status,
            )

            if goal is None:
                raise LearningGoalNotFoundError()

            self.db.commit()
            self.db.refresh(goal)

            return self._build_goal_response(goal)

        except Exception:
            self.db.rollback()
            raise
