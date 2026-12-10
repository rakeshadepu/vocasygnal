from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.learning_resource import LearningResourceRecommendationItem


class NextSkillRecommendationItem(BaseModel):
    skill_id: UUID
    skill_name: str
    priority: str
    stage: str
    jobs_requiring_skill: int
    demand_percentage: float
    estimated_hours: int
    learning_status: str
    opportunity_score: float = Field(ge=0, le=100)
    recommendation_reason: str
    resources: list[LearningResourceRecommendationItem]
    is_ready: bool = True
    missing_prerequisites: list[str] = Field(default_factory=list)


class NextSkillRecommendationResponse(BaseModel):
    candidate_id: UUID
    jobs_analyzed: int
    total_recommendations: int
    recommendations: list[NextSkillRecommendationItem]
