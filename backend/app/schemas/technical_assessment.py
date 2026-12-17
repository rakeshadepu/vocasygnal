from datetime import datetime
from typing import Literal, Self
from urllib.parse import urlparse
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AssessmentType = Literal["coding_test", "take_home", "technical", "case_study", "other"]
AssessmentStatus = Literal[
    "pending", "in_progress", "submitted", "completed", "overdue", "cancelled"
]


def validate_http_url(value: str | None) -> str | None:
    if value is None:
        return None

    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must use HTTP or HTTPS")

    return value


class TechnicalAssessmentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    assessment_type: AssessmentType
    instructions: str | None = Field(default=None, max_length=10000)
    assessment_url: str | None = Field(default=None, max_length=2048)
    assigned_at: datetime
    due_at: datetime | None = None

    @field_validator("assigned_at", "due_at")
    @classmethod
    def validate_timezone(
        cls,
        value: datetime | None,
    ) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("Datetime values must include a timezone")
        return value

    @field_validator("assessment_url")
    @classmethod
    def validate_assessment_url(cls, value: str | None) -> str | None:
        return validate_http_url(value)

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if (
            self.assigned_at is not None
            and self.due_at is not None
            and self.due_at < self.assigned_at
        ):
            raise ValueError("Due date cannot be earlier than assigned date")
        return self


class TechnicalAssessmentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    assessment_type: AssessmentType | None = None
    instructions: str | None = Field(default=None, max_length=10000)
    assessment_url: str | None = Field(default=None, max_length=2048)
    assigned_at: datetime | None = None
    due_at: datetime | None = None
    submitted_at: datetime | None = None
    submission_url: str | None = Field(default=None, max_length=2048)
    status: AssessmentStatus | None = None
    result_notes: str | None = Field(default=None, max_length=10000)

    @field_validator("assigned_at", "due_at", "submitted_at")
    @classmethod
    def validate_timezone(
        cls,
        value: datetime | None,
    ) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("Datetime values must include a timezone")
        return value

    @field_validator("assessment_url", "submission_url")
    @classmethod
    def validate_urls(cls, value: str | None) -> str | None:
        return validate_http_url(value)

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if (
            self.assigned_at is not None
            and self.due_at is not None
            and self.due_at < self.assigned_at
        ):
            raise ValueError("Due date cannot be earlier than assigned date")

        if (
            self.assigned_at is not None
            and self.submitted_at is not None
            and self.submitted_at < self.assigned_at
        ):
            raise ValueError("Submission date cannot be earlier than assigned date")

        return self


class TechnicalAssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
    title: str
    assessment_type: AssessmentType
    instructions: str | None
    assessment_url: str | None
    assigned_at: datetime | None
    due_at: datetime | None
    submitted_at: datetime | None
    submission_url: str | None
    status: AssessmentStatus
    result_notes: str | None
    created_at: datetime
    updated_at: datetime


class TechnicalAssessmentListResponse(BaseModel):
    items: list[TechnicalAssessmentResponse]
    total: int
