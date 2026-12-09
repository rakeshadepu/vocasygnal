from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

ResourceType = Literal["course", "tutorial", "documentation", "project"]
ResourceDifficulty = Literal["beginner", "intermediate", "advanced"]
ResourceCostType = Literal["free", "paid"]
LearningResourceStatus = Literal["planned", "in_progress", "completed"]


class LearningResourceCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    description: str | None = None
    url: HttpUrl
    provider: str = Field(min_length=2, max_length=150)
    resource_type: ResourceType
    difficulty: ResourceDifficulty
    cost_type: ResourceCostType = "free"
    estimated_hours: int | None = Field(default=None, gt=0)
    skill_ids: list[UUID] = Field(min_length=1)


class LearningResourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str | None
    url: HttpUrl
    provider: str
    resource_type: ResourceType
    difficulty: ResourceDifficulty
    cost_type: ResourceCostType
    estimated_hours: int | None
    skill_ids: list[UUID]
    skill_names: list[str]


class LearningResourceProgressUpdate(BaseModel):
    status: LearningResourceStatus


class LearningResourceProgressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    goal_id: UUID
    resource_id: UUID
    status: LearningResourceStatus


class LearningResourceRecommendationItem(BaseModel):
    resource: LearningResourceResponse
    progress_id: UUID | None = None
    status: LearningResourceStatus | None = None
    relevance_reason: str


class LearningResourceRecommendationResponse(BaseModel):
    candidate_id: UUID
    goal_id: UUID
    skill_name: str
    total_resources: int
    resources: list[LearningResourceRecommendationItem]
