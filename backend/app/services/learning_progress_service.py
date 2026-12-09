from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.repositories.learning_progress_repository import (
    LearningProgressRepository,
)
from app.schemas.learning_progress import (
    LearningHoursAnalytics,
    LearningProgressOverview,
    LearningProgressResponse,
    LearningResourceAnalytics,
    RecentLearningActivity,
    SkillLearningProgress,
)


class LearningProgressService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = LearningProgressRepository(db)

    @staticmethod
    def _percentage(completed: int, total: int) -> float:
        if total == 0:
            return 0.0
        return round(completed / total * 100, 2)

    def get_candidate_progress(
        self,
        candidate_id: UUID,
    ) -> LearningProgressResponse:
        candidate = self.db.get(Candidate, candidate_id)
        if candidate is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate not found.",
            )

        goals = self.repository.get_candidate_goals(candidate_id)

        completed_goals = sum(goal.status == "completed" for goal in goals)
        in_progress_goals = sum(goal.status == "in_progress" for goal in goals)
        planned_goals = sum(goal.status == "planned" for goal in goals)

        total_hours = sum(goal.estimated_hours for goal in goals)
        completed_hours = sum(
            goal.estimated_hours for goal in goals if goal.status == "completed"
        )

        all_resources = [
            progress for goal in goals for progress in goal.resource_progress
        ]
        completed_resources = sum(item.status == "completed" for item in all_resources)
        in_progress_resources = sum(
            item.status == "in_progress" for item in all_resources
        )
        planned_resources = sum(item.status == "planned" for item in all_resources)

        skill_progress = []
        for goal in goals:
            total = len(goal.resource_progress)
            completed = sum(
                item.status == "completed" for item in goal.resource_progress
            )
            skill_percentage = (
                100.0
                if goal.status == "completed"
                else self._percentage(completed, total)
            )

            skill_progress.append(
                SkillLearningProgress(
                    skill_id=goal.skill_id,
                    skill_name=goal.skill.name,
                    goal_status=goal.status,
                    estimated_hours=goal.estimated_hours,
                    completed_hours=(
                        goal.estimated_hours if goal.status == "completed" else 0
                    ),
                    remaining_hours=(
                        0 if goal.status == "completed" else goal.estimated_hours
                    ),
                    total_resources=total,
                    completed_resources=completed,
                    completion_percentage=skill_percentage,
                )
            )

        activities: list[tuple[float, RecentLearningActivity]] = []
        for goal in goals:
            activities.append(
                (
                    goal.updated_at.timestamp(),
                    RecentLearningActivity(
                        activity_type="learning_goal",
                        item_name=goal.skill.name,
                        status=goal.status,
                        updated_at=goal.updated_at.isoformat(),
                    ),
                )
            )

            for progress in goal.resource_progress:
                activities.append(
                    (
                        progress.updated_at.timestamp(),
                        RecentLearningActivity(
                            activity_type="learning_resource",
                            item_name=progress.resource.title,
                            status=progress.status,
                            updated_at=progress.updated_at.isoformat(),
                        ),
                    )
                )

        activities.sort(key=lambda item: item[0], reverse=True)

        return LearningProgressResponse(
            candidate_id=candidate_id,
            overview=LearningProgressOverview(
                total_goals=len(goals),
                completed_goals=completed_goals,
                in_progress_goals=in_progress_goals,
                planned_goals=planned_goals,
                completion_percentage=self._percentage(
                    completed_goals,
                    len(goals),
                ),
            ),
            hours=LearningHoursAnalytics(
                total_estimated_hours=total_hours,
                completed_hours=completed_hours,
                remaining_hours=total_hours - completed_hours,
            ),
            resources=LearningResourceAnalytics(
                total_resources=len(all_resources),
                completed_resources=completed_resources,
                in_progress_resources=in_progress_resources,
                planned_resources=planned_resources,
                completion_percentage=self._percentage(
                    completed_resources,
                    len(all_resources),
                ),
            ),
            skill_progress=skill_progress,
            recent_activity=[item[1] for item in activities[:10]],
        )
