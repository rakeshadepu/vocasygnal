from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.job_application import JobApplicationResponse

FollowUpKind = Literal["overdue", "upcoming", "all"]


class ApplicationStatusCounts(BaseModel):
    applied: int = 0
    assessment: int = 0
    interview: int = 0
    offer: int = 0
    rejected: int = 0
    withdrawn: int = 0


class ApplicationInsightsResponse(BaseModel):
    total_applications: int
    active_applications: int
    interview_count: int
    offer_count: int
    rejected_count: int
    overdue_follow_ups: int
    upcoming_follow_ups: int
    status_counts: ApplicationStatusCounts
    offer_rate: float = Field(ge=0, le=1)
    interview_progression_rate: float = Field(ge=0, le=1)
    offer_rate_denominator: str
    interview_progression_denominator: str


class FollowUpListResponse(BaseModel):
    items: list[JobApplicationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    kind: FollowUpKind
    start_date: date | None
    end_date: date | None
