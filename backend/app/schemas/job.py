import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class JobCreate(BaseModel):
    company_id: uuid.UUID
    title: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=20)
    location: str | None = Field(default=None, max_length=255)
    employment_type: str | None = Field(default=None, max_length=100)

    source: str = Field(min_length=2, max_length=100)
    external_id: str = Field(min_length=1, max_length=255)

    source_url: HttpUrl | None = None
    posted_at: datetime | None = None


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = Field(default=None, min_length=20)
    location: str | None = Field(default=None, max_length=255)
    employment_type: str | None = Field(default=None, max_length=100)
    source_url: HttpUrl | None = None
    posted_at: datetime | None = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    title: str
    description: str
    location: str | None
    employment_type: str | None
    source: str
    external_id: str
    source_url: str | None
    posted_at: datetime | None
    created_at: datetime


class JobListResponse(BaseModel):
    items: list[JobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class JobRecommendationRequest(BaseModel):
    candidate_skills: list[str] = Field(
        min_length=1,
        max_length=50,
    )

    location: str | None = Field(
        default=None,
        max_length=255,
    )

    employment_type: str | None = Field(
        default=None,
        max_length=100,
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=50,
    )


class SkillScoreBreakdown(BaseModel):
    skill_name: str
    matched: bool
    proficiency: str | None
    years_experience: float | None
    proficiency_score: float
    experience_score: float
    requirement_weight: float
    contribution_percentage: float


class JobRecommendationItem(BaseModel):
    job: JobResponse
    match_percentage: float
    personalization_score: float
    personalization_reason: str | None = None
    matched_skills: list[str]
    missing_skills: list[str]
    skill_score_breakdown: list[SkillScoreBreakdown] = Field(default_factory=list)


class JobRecommendationResponse(BaseModel):
    candidate_skills: list[str]
    total: int
    items: list[JobRecommendationItem]


class CandidateJobRecommendationResponse(BaseModel):
    candidate_id: uuid.UUID
    candidate_skills: list[str]
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[JobRecommendationItem]
