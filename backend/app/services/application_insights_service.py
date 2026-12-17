from datetime import date, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.application_insights_repository import (
    ApplicationInsightsRepository,
)
from app.repositories.candidate_repository import CandidateRepository
from app.services.job_application_service import (
    ApplicationCandidateNotFoundError,
)


class InvalidFollowUpDateRangeError(Exception):
    pass


class ApplicationInsightsService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidates = CandidateRepository(db)
        self.insights = ApplicationInsightsRepository(db)

    def _validate_candidate(self, candidate_id: UUID) -> None:
        if self.candidates.get_by_id(candidate_id) is None:
            raise ApplicationCandidateNotFoundError()

    def get_insights(self, candidate_id: UUID) -> dict[str, object]:
        self._validate_candidate(candidate_id)

        today = date.today()
        counts = self.insights.get_status_counts(candidate_id)
        total = self.insights.count_applications(candidate_id)

        interview_count = counts["interview"]
        offer_count = counts["offer"]

        overdue = self.insights.count_follow_ups(
            candidate_id,
            start_date=date.min,
            end_date=today - timedelta(days=1),
        )

        upcoming = self.insights.count_follow_ups(
            candidate_id,
            start_date=today,
            end_date=today + timedelta(days=7),
        )

        progressed = interview_count + offer_count

        return {
            "total_applications": total,
            "active_applications": (total - counts["rejected"] - counts["withdrawn"]),
            "interview_count": interview_count,
            "offer_count": offer_count,
            "rejected_count": counts["rejected"],
            "overdue_follow_ups": overdue,
            "upcoming_follow_ups": upcoming,
            "status_counts": counts,
            "offer_rate": offer_count / total if total else 0.0,
            "interview_progression_rate": (progressed / total if total else 0.0),
            "offer_rate_denominator": "total applications",
            "interview_progression_denominator": "total applications",
        }

    def list_follow_ups(
        self,
        candidate_id: UUID,
        *,
        kind: str,
        start_date: date | None,
        end_date: date | None,
        page: int,
        page_size: int,
        descending: bool,
    ) -> tuple[list, int]:
        self._validate_candidate(candidate_id)

        if start_date is not None and end_date is not None and start_date > end_date:
            raise InvalidFollowUpDateRangeError()

        return self.insights.list_follow_ups(
            candidate_id,
            kind=kind,
            today=date.today(),
            start_date=start_date,
            end_date=end_date,
            page=page,
            page_size=page_size,
            descending=descending,
        )
