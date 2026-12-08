import uuid

from pydantic import BaseModel

from app.schemas.job import JobResponse, SkillScoreBreakdown


class RecommendationPersonalizationExplanation(BaseModel):
    feedback_status: str | None
    feedback_boost: float
    base_match_score: float
    final_personalization_score: float
    reason: str | None
    excluded_from_recommendations: bool
    exclusion_reason: str | None


class RecommendationExplanationResponse(BaseModel):
    candidate_id: uuid.UUID
    job: JobResponse

    match_percentage: float
    personalization_score: float

    summary: str

    matched_skills: list[str]
    missing_skills: list[str]

    skill_score_breakdown: list[SkillScoreBreakdown]

    scoring_method: str
    personalization: RecommendationPersonalizationExplanation
