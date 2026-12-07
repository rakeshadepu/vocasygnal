import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.recommendation_feedback import RecommendationFeedback
from app.repositories.candidate_repository import CandidateRepository
from app.repositories.job_repository import JobRepository
from app.repositories.recommendation_feedback_repository import (
    RecommendationFeedbackRepository,
)
from app.schemas.recommendation_feedback import RecommendationFeedbackCreate


class FeedbackCandidateNotFoundError(Exception):
    pass


class FeedbackJobNotFoundError(Exception):
    pass


class RecommendationFeedbackNotFoundError(Exception):
    pass


class RecommendationFeedbackService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateRepository(db)
        self.jobs = JobRepository(db)
        self.feedback = RecommendationFeedbackRepository(db)

    def set_feedback(
        self,
        candidate_id: uuid.UUID,
        job_id: uuid.UUID,
        data: RecommendationFeedbackCreate,
    ) -> RecommendationFeedback:
        if self.candidates.get_by_id(candidate_id) is None:
            raise FeedbackCandidateNotFoundError()

        if self.jobs.get_by_id(job_id) is None:
            raise FeedbackJobNotFoundError()

        try:
            existing = self.feedback.get_by_candidate_and_job(
                candidate_id,
                job_id,
            )

            if existing:
                result = self.feedback.update(existing, data.status)
            else:
                result = self.feedback.create(
                    candidate_id,
                    job_id,
                    data.status,
                )

            self.db.commit()
            self.db.refresh(result)
            return result

        except IntegrityError as exc:
            self.db.rollback()
            raise ValueError("Could not save recommendation feedback") from exc

    def get_feedback(
        self,
        candidate_id: uuid.UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[RecommendationFeedback], int]:
        if self.candidates.get_by_id(candidate_id) is None:
            raise FeedbackCandidateNotFoundError()

        return self.feedback.get_by_candidate(
            candidate_id,
            page,
            page_size,
        )

    def delete_feedback(
        self,
        candidate_id: uuid.UUID,
        job_id: uuid.UUID,
    ) -> None:
        if self.candidates.get_by_id(candidate_id) is None:
            raise FeedbackCandidateNotFoundError()

        feedback = self.feedback.get_by_candidate_and_job(
            candidate_id,
            job_id,
        )

        if feedback is None:
            raise RecommendationFeedbackNotFoundError()

        self.feedback.delete(feedback)
        self.db.commit()
