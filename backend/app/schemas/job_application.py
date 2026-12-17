from datetime import date, datetime
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

ApplicationStatus = Literal[
    "applied",
    "assessment",
    "interview",
    "offer",
    "rejected",
    "withdrawn",
]


class JobApplicationCreate(BaseModel):
    job_id: UUID
    status: ApplicationStatus = "applied"
    application_date: date = Field(default_factory=date.today)
    follow_up_date: date | None = None
    notes: str | None = Field(default=None, max_length=10000)

    @model_validator(mode="after")
    def validate_follow_up_date(self) -> Self:
        if (
            self.follow_up_date is not None
            and self.follow_up_date < self.application_date
        ):
            raise ValueError("Follow-up date cannot be earlier than application date")
        return self


class JobApplicationUpdate(BaseModel):
    status: ApplicationStatus | None = None
    application_date: date | None = None
    follow_up_date: date | None = None
    notes: str | None = Field(default=None, max_length=10000)

    @model_validator(mode="after")
    def validate_follow_up_date(self) -> Self:
        if (
            self.application_date is not None
            and self.follow_up_date is not None
            and self.follow_up_date < self.application_date
        ):
            raise ValueError("Follow-up date cannot be earlier than application date")
        return self


class JobApplicationCompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    website: str | None
    industry: str | None


class JobApplicationJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    location: str | None
    employment_type: str | None
    source_url: str | None
    company: JobApplicationCompanyResponse


class JobApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    job_id: UUID
    status: ApplicationStatus
    application_date: date
    follow_up_date: date | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
    job: JobApplicationJobResponse


class JobApplicationListResponse(BaseModel):
    items: list[JobApplicationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
