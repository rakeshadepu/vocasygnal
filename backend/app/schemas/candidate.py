import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Proficiency = Literal[
    "beginner",
    "intermediate",
    "advanced",
    "expert",
]


class CandidateCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    email: str = Field(min_length=5, max_length=255)
    headline: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=255)


class CandidateUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=255)
    email: str | None = Field(default=None, min_length=5, max_length=255)
    headline: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=255)


class CandidateSkillCreate(BaseModel):
    skill_name: str = Field(min_length=1, max_length=150)
    proficiency: Proficiency = "intermediate"
    years_experience: float | None = Field(
        default=None,
        ge=0,
        le=60,
    )


class CandidateSkillUpdate(BaseModel):
    proficiency: Proficiency | None = None
    years_experience: float | None = Field(
        default=None,
        ge=0,
        le=60,
    )


class CandidateSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    skill_id: uuid.UUID
    proficiency: Proficiency
    years_experience: float | None
    skill_name: str


class CandidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: str
    headline: str | None
    location: str | None
    created_at: datetime
    updated_at: datetime
    skills: list[CandidateSkillResponse] = Field(default_factory=list)


class CandidateListResponse(BaseModel):
    items: list[CandidateResponse]
    total: int
