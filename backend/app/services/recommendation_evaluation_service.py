import math
import uuid

from sqlalchemy.orm import Session

from app.repositories.recommendation_feedback_repository import (
    RecommendationFeedbackRepository,
)
from app.schemas.recommendation_evaluation import (
    RecommendationEvaluationResponse,
)
from app.services.candidate_service import CandidateService
from app.services.recommendation_service import (
    JobRecommendationService,
    NoRecognizedCandidateSkillsError,
)


class RecommendationEvaluationService:
    RELEVANCE_GRADES = {
        "saved": 2,
        "interested": 1,
    }

    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateService(db)
        self.recommendations = JobRecommendationService(db)
        self.feedback = RecommendationFeedbackRepository(db)

    @staticmethod
    def _dcg(relevance_scores: list[int]) -> float:
        return sum(
            relevance / math.log2(rank + 2)
            for rank, relevance in enumerate(relevance_scores)
        )

    @classmethod
    def _ndcg(
        cls,
        relevance_scores: list[int],
        ideal_relevance_scores: list[int],
    ) -> float:
        dcg = cls._dcg(relevance_scores)
        ideal_dcg = cls._dcg(ideal_relevance_scores)

        if ideal_dcg == 0:
            return 0.0

        return dcg / ideal_dcg

    def evaluate(
        self,
        candidate_id: uuid.UUID,
        k: int,
    ) -> RecommendationEvaluationResponse:
        candidate = self.candidates.get_candidate(candidate_id)

        if not candidate.skills:
            raise NoRecognizedCandidateSkillsError()

        recommendations = self.recommendations.recommend_for_candidate(
            candidate_id=candidate_id,
            candidate_skills=candidate.skills,
            location=None,
            employment_type=None,
            min_match=0,
            page=1,
            page_size=k,
        )

        feedback_records = self.feedback.get_all_by_candidate(candidate_id)

        relevance_by_job = {
            item.job_id: self.RELEVANCE_GRADES[item.status]
            for item in feedback_records
            if item.status in self.RELEVANCE_GRADES
        }

        ranked_relevance = [
            relevance_by_job.get(item.job.id, 0) for item in recommendations.items
        ]

        relevant_feedback_count = len(relevance_by_job)

        relevant_recommendations = sum(score > 0 for score in ranked_relevance)

        precision = relevant_recommendations / k

        recall = (
            relevant_recommendations / relevant_feedback_count
            if relevant_feedback_count > 0
            else 0.0
        )

        ideal_relevance = sorted(
            relevance_by_job.values(),
            reverse=True,
        )[:k]

        ndcg = self._ndcg(ranked_relevance, ideal_relevance)

        return RecommendationEvaluationResponse(
            candidate_id=candidate_id,
            k=k,
            recommendations_evaluated=len(recommendations.items),
            relevant_feedback_count=relevant_feedback_count,
            precision_at_k=round(precision, 4),
            recall_at_k=round(recall, 4),
            ndcg_at_k=round(ndcg, 4),
        )
