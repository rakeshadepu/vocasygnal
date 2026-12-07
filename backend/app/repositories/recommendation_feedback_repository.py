import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.recommendation_feedback import RecommendationFeedback


class RecommendationFeedbackRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_candidate_and_job(
        self,
        candidate_id: uuid.UUID,
        job_id: uuid.UUID,
    ) -> RecommendationFeedback | None:
        statement = select(RecommendationFeedback).where(
            RecommendationFeedback.candidate_id == candidate_id,
            RecommendationFeedback.job_id == job_id,
        )
        return self.db.scalar(statement)

    def get_all_by_candidate(
        self,
        candidate_id: uuid.UUID,
    ) -> list[RecommendationFeedback]:
        statement = (
            select(RecommendationFeedback)
            .where(RecommendationFeedback.candidate_id == candidate_id)
            .order_by(RecommendationFeedback.updated_at.desc())
        )

        return list(self.db.scalars(statement).all())

    def get_recommendation_feedback(
        self,
        candidate_id: uuid.UUID,
    ) -> list[RecommendationFeedback]:
        statement = select(RecommendationFeedback).where(
            RecommendationFeedback.candidate_id == candidate_id,
            RecommendationFeedback.status.in_(
                ["interested", "saved", "not_interested", "applied"]
            ),
        )

        return list(self.db.scalars(statement).all())

    def get_by_candidate_and_jobs(
        self,
        candidate_id: uuid.UUID,
        job_ids: list[uuid.UUID],
    ) -> list[RecommendationFeedback]:
        if not job_ids:
            return []

        statement = select(RecommendationFeedback).where(
            RecommendationFeedback.candidate_id == candidate_id,
            RecommendationFeedback.job_id.in_(job_ids),
        )

        return list(self.db.scalars(statement).all())

    def create(
        self,
        candidate_id: uuid.UUID,
        job_id: uuid.UUID,
        status: str,
    ) -> RecommendationFeedback:
        feedback = RecommendationFeedback(
            candidate_id=candidate_id,
            job_id=job_id,
            status=status,
        )
        self.db.add(feedback)
        self.db.flush()
        return feedback

    def update(
        self,
        feedback: RecommendationFeedback,
        status: str,
    ) -> RecommendationFeedback:
        feedback.status = status
        self.db.flush()
        return feedback

    def delete(self, feedback: RecommendationFeedback) -> None:
        self.db.delete(feedback)

    def get_by_candidate(
        self,
        candidate_id: uuid.UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[RecommendationFeedback], int]:
        statement = (
            select(RecommendationFeedback)
            .where(RecommendationFeedback.candidate_id == candidate_id)
            .order_by(RecommendationFeedback.updated_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        count_statement = (
            select(func.count())
            .select_from(RecommendationFeedback)
            .where(RecommendationFeedback.candidate_id == candidate_id)
        )

        items = list(self.db.scalars(statement).all())
        total = self.db.scalar(count_statement) or 0

        return items, total
