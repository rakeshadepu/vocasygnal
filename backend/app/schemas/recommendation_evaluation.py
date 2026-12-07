from uuid import UUID

from pydantic import BaseModel


class RecommendationEvaluationResponse(BaseModel):
    candidate_id: UUID
    k: int
    recommendations_evaluated: int
    relevant_feedback_count: int
    precision_at_k: float
    recall_at_k: float
    ndcg_at_k: float
