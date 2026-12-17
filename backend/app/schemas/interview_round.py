from datetime import datetime
from typing import Literal
from urllib.parse import urlparse
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

InterviewType = Literal["phone", "video", "onsite", "technical", "behavioral", "other"]
InterviewStatus = Literal["scheduled", "completed", "cancelled"]
InterviewOutcome = Literal["pending", "positive", "negative", "needs_follow_up"]


def validate_http_url(value: str | None) -> str | None:
    if value is None:
        return None

    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must use HTTP or HTTPS")

    return value


class InterviewRoundCreate(BaseModel):
    round_number: int = Field(ge=1)
    title: str = Field(min_length=1, max_length=255)
    interview_type: InterviewType
    scheduled_at: datetime
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    location: str | None = Field(default=None, max_length=500)
    meeting_url: str | None = Field(default=None, max_length=2048)
    interviewer_name: str | None = Field(default=None, max_length=255)
    interviewer_email: str | None = Field(default=None, max_length=255)
    preparation_notes: str | None = Field(default=None, max_length=10000)

    @field_validator("scheduled_at")
    @classmethod
    def validate_scheduled_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("scheduled_at must include a timezone")
        return value

    @field_validator("meeting_url")
    @classmethod
    def validate_meeting_url(cls, value: str | None) -> str | None:
        return validate_http_url(value)


class InterviewRoundUpdate(BaseModel):
    round_number: int | None = Field(default=None, ge=1)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    interview_type: InterviewType | None = None
    scheduled_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    location: str | None = Field(default=None, max_length=500)
    meeting_url: str | None = Field(default=None, max_length=2048)
    interviewer_name: str | None = Field(default=None, max_length=255)
    interviewer_email: str | None = Field(default=None, max_length=255)
    preparation_notes: str | None = Field(default=None, max_length=10000)
    feedback: str | None = Field(default=None, max_length=10000)
    status: InterviewStatus | None = None
    outcome: InterviewOutcome | None = None

    @field_validator("scheduled_at")
    @classmethod
    def validate_scheduled_at(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("scheduled_at must include a timezone")
        return value

    @field_validator("meeting_url")
    @classmethod
    def validate_meeting_url(cls, value: str | None) -> str | None:
        return validate_http_url(value)


class InterviewRoundResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
    round_number: int
    title: str
    interview_type: InterviewType
    scheduled_at: datetime
    duration_minutes: int | None
    location: str | None
    meeting_url: str | None
    interviewer_name: str | None
    interviewer_email: str | None
    preparation_notes: str | None
    feedback: str | None
    status: InterviewStatus
    outcome: InterviewOutcome
    created_at: datetime
    updated_at: datetime


class InterviewRoundListResponse(BaseModel):
    items: list[InterviewRoundResponse]
    total: int
