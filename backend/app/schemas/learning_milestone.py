import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

MilestoneStatus = Literal["planned", "in_progress", "completed"]


class LearningMilestoneCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    estimated_hours: int = Field(gt=0)


class LearningMilestoneUpdate(BaseModel):
    status: MilestoneStatus


class LearningMilestoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    goal_id: uuid.UUID
    title: str
    description: str | None
    estimated_hours: int
    status: MilestoneStatus
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime
