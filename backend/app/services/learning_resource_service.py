from typing import cast
from uuid import UUID

from fastapi import HTTPException, status
from pydantic import HttpUrl, TypeAdapter
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.candidate_learning_goal import CandidateLearningGoal
from app.models.candidate_learning_resource import CandidateLearningResource
from app.models.learning_resource import LearningResource
from app.models.learning_resource_skill import LearningResourceSkill
from app.repositories.candidate_learning_resource_repository import (
    CandidateLearningResourceRepository,
)
from app.repositories.learning_resource_repository import (
    LearningResourceRepository,
)
from app.repositories.learning_roadmap_repository import (
    LearningRoadmapRepository,
)
from app.repositories.skill_repository import SkillRepository
from app.schemas.learning_resource import (
    LearningResourceCreate,
    LearningResourceProgressResponse,
    LearningResourceRecommendationItem,
    LearningResourceRecommendationResponse,
    LearningResourceResponse,
    LearningResourceStatus,
    ResourceCostType,
    ResourceDifficulty,
    ResourceType,
)


class LearningResourceService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.resource_repository = LearningResourceRepository(db)
        self.progress_repository = CandidateLearningResourceRepository(db)
        self.roadmap_repository = LearningRoadmapRepository(db)
        self.skill_repository = SkillRepository(db)

    def create_resource(
        self,
        payload: LearningResourceCreate,
    ) -> LearningResourceResponse:
        if self.resource_repository.get_by_url(str(payload.url)):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A learning resource with this URL already exists.",
            )

        skills = self.skill_repository.get_by_ids(payload.skill_ids)

        if len(skills) != len(set(payload.skill_ids)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more skills were not found.",
            )

        resource = LearningResource(
            title=payload.title,
            description=payload.description,
            url=str(payload.url),
            provider=payload.provider,
            resource_type=payload.resource_type,
            difficulty=payload.difficulty,
            cost_type=payload.cost_type,
            estimated_hours=payload.estimated_hours,
        )

        resource.skill_associations = [
            LearningResourceSkill(skill_id=skill.id) for skill in skills
        ]

        try:
            self.resource_repository.create(resource)
            self.db.commit()
            self.db.refresh(resource)
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A learning resource with this URL already exists.",
            ) from None

        return self._serialize_resource(resource)

    def recommend_for_goal(
        self,
        candidate_id: UUID,
        goal_id: UUID,
    ) -> LearningResourceRecommendationResponse:
        goal = self._get_candidate_goal(candidate_id, goal_id)

        resources = self.resource_repository.get_by_skill_ids([goal.skill_id])
        progress_records = self.progress_repository.get_by_goal(goal_id)

        progress_map = {progress.resource_id: progress for progress in progress_records}

        difficulty_order = {
            "foundation": "beginner",
            "intermediate": "intermediate",
            "advanced": "advanced",
        }
        preferred_difficulty = difficulty_order.get(
            goal.stage,
            "beginner",
        )

        difficulty_rank = {
            difficulty: 0 if difficulty == preferred_difficulty else 1
            for difficulty in ("beginner", "intermediate", "advanced")
        }

        recommendations = []

        for resource in resources:
            progress = progress_map.get(resource.id)

            if resource.difficulty == preferred_difficulty:
                reason = "Matches your current learning stage."
            else:
                reason = "Covers a skill in your learning roadmap."

            if resource.cost_type == "free":
                reason += " Free resource."

            recommendations.append(
                (
                    resource,
                    progress,
                    difficulty_rank.get(resource.difficulty, 2),
                )
            )

        recommendations.sort(
            key=lambda item: (
                item[2],
                item[0].cost_type != "free",
                item[0].estimated_hours or 999,
                item[0].title.lower(),
            )
        )

        items = [
            LearningResourceRecommendationItem(
                resource=self._serialize_resource(resource),
                progress_id=progress.id if progress else None,
                status=(
                    cast(LearningResourceStatus, progress.status) if progress else None
                ),
                relevance_reason=reason,
            )
            for resource, progress, _ in recommendations
            for reason in [
                (
                    "Matches your current learning stage."
                    if resource.difficulty == preferred_difficulty
                    else "Covers a skill in your learning roadmap."
                )
                + (" Free resource." if resource.cost_type == "free" else "")
            ]
        ]

        return LearningResourceRecommendationResponse(
            candidate_id=candidate_id,
            goal_id=goal_id,
            skill_name=goal.skill_name,
            total_resources=len(items),
            resources=items,
        )

    def update_progress(
        self,
        candidate_id: UUID,
        goal_id: UUID,
        resource_id: UUID,
        new_status: LearningResourceStatus,
    ) -> LearningResourceProgressResponse:
        goal = self._get_candidate_goal(candidate_id, goal_id)

        resource = self.resource_repository.get_by_id(resource_id)

        if resource is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Learning resource not found.",
            )

        if not any(
            association.skill_id == goal.skill_id
            for association in resource.skill_associations
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Resource is not associated with this learning goal's skill.",
            )

        progress = self.progress_repository.get_by_goal_and_resource(
            goal_id,
            resource_id,
        )

        if progress is None:
            progress = CandidateLearningResource(
                goal_id=goal_id,
                resource_id=resource_id,
                status=new_status,
            )
            self.progress_repository.create(progress)
        else:
            self.progress_repository.update_status(progress, new_status)

        self.db.commit()
        self.db.refresh(progress)

        return LearningResourceProgressResponse.model_validate(progress)

    def _get_candidate_goal(
        self,
        candidate_id: UUID,
        goal_id: UUID,
    ) -> CandidateLearningGoal:
        goal = self.roadmap_repository.get_by_candidate_and_id(
            candidate_id,
            goal_id,
        )

        if goal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Learning goal not found for this candidate.",
            )

        return goal

    @staticmethod
    def _serialize_resource(
        resource: LearningResource,
    ) -> LearningResourceResponse:
        associations = resource.skill_associations

        return LearningResourceResponse(
            id=resource.id,
            title=resource.title,
            description=resource.description,
            url=TypeAdapter(HttpUrl).validate_python(resource.url),
            provider=resource.provider,
            resource_type=cast(ResourceType, resource.resource_type),
            difficulty=cast(ResourceDifficulty, resource.difficulty),
            cost_type=cast(ResourceCostType, resource.cost_type),
            estimated_hours=resource.estimated_hours,
            skill_ids=[association.skill_id for association in associations],
            skill_names=[association.skill.name for association in associations],
        )

    def get_resources(
        self,
        resource_type: str | None = None,
        difficulty: str | None = None,
        cost_type: str | None = None,
    ) -> list[LearningResourceResponse]:
        resources = self.resource_repository.get_all(
            resource_type=resource_type,
            difficulty=difficulty,
            cost_type=cost_type,
        )
        return [self._serialize_resource(resource) for resource in resources]
