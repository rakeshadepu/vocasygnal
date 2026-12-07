from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

FeedbackStatus = Literal[
    "interested",
    "not_interested",
    "saved",
    "applied",
]


class RecommendationFeedbackCreate(BaseModel):
    status: FeedbackStatus = Field(description="Candidate feedback status for the job")


class RecommendationFeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    job_id: UUID
    status: FeedbackStatus
    created_at: datetime
    updated_at: datetime


class RecommendationFeedbackListResponse(BaseModel):
    items: list[RecommendationFeedbackResponse]
    total: int
    page: int
    page_size: int
