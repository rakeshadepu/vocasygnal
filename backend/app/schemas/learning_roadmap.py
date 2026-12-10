import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

LearningStatus = Literal["planned", "in_progress", "completed"]


class LearningGoalUpdate(BaseModel):
    status: LearningStatus


class LearningGoalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    skill_id: uuid.UUID
    skill_name: str
    stage: str
    estimated_hours: int
    jobs_requiring_skill: int
    demand_percentage: float
    priority: str
    status: LearningStatus
    created_at: datetime
    updated_at: datetime

    total_milestones: int = 0
    completed_milestones: int = 0
    milestone_completion_percentage: float = 0.0

    prerequisites: list[str] = Field(default_factory=list)
    missing_prerequisites: list[str] = Field(default_factory=list)
    is_ready: bool = True
    is_blocked: bool = False


class LearningRoadmapResponse(BaseModel):
    candidate_id: uuid.UUID

    total_goals: int
    completed_goals: int
    in_progress_goals: int
    planned_goals: int

    total_estimated_hours: int
    completed_estimated_hours: int
    remaining_estimated_hours: int

    completion_percentage: float
    ready_goals: int
    blocked_goals: int

    goals: list[LearningGoalResponse] = Field(default_factory=list)
