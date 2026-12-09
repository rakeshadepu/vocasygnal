from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.learning_roadmap_repository import (
    LearningRoadmapRepository,
)
from app.schemas.next_skill import (
    NextSkillRecommendationItem,
    NextSkillRecommendationResponse,
)
from app.services.candidate_service import CandidateService
from app.services.learning_resource_service import LearningResourceService
from app.services.recommendation_service import (
    JobRecommendationService,
    NoRecognizedCandidateSkillsError,
)


class NextSkillRecommendationService:
    PRIORITY_SCORES = {
        "high": 100.0,
        "medium": 65.0,
        "low": 30.0,
    }

    READINESS_SCORES = {
        "planned": 100.0,
        "in_progress": 70.0,
    }

    def __init__(self, db: Session) -> None:
        self.candidates = CandidateService(db)
        self.goals = LearningRoadmapRepository(db)
        self.recommendations = JobRecommendationService(db)
        self.resources = LearningResourceService(db)

    @staticmethod
    def _calculate_opportunity_score(
        *,
        demand_percentage: float,
        priority: str,
        learning_status: str,
        jobs_requiring_skill: int,
        maximum_job_demand: int,
    ) -> float:
        market_demand_score = min(max(demand_percentage, 0.0), 100.0)

        priority_score = NextSkillRecommendationService.PRIORITY_SCORES.get(
            priority,
            0.0,
        )

        readiness_score = NextSkillRecommendationService.READINESS_SCORES.get(
            learning_status,
            0.0,
        )

        opportunity_coverage_score = (
            jobs_requiring_skill / maximum_job_demand * 100
            if maximum_job_demand > 0
            else 0.0
        )

        score = (
            market_demand_score * 0.40
            + priority_score * 0.25
            + readiness_score * 0.20
            + opportunity_coverage_score * 0.15
        )

        return round(min(max(score, 0.0), 100.0), 2)

    def recommend_next_skills(
        self,
        candidate_id: UUID,
        location: str | None = None,
        employment_type: str | None = None,
        min_match: float = 0,
        limit: int = 10,
    ) -> NextSkillRecommendationResponse:
        candidate = self.candidates.get_candidate(candidate_id)

        if not candidate.skills:
            raise NoRecognizedCandidateSkillsError()

        skill_gaps = self.recommendations.analyze_candidate_skill_gaps(
            candidate_id=candidate_id,
            candidate_skills=candidate.skills,
            location=location,
            employment_type=employment_type,
            min_match=min_match,
        )

        goals = self.goals.get_by_candidate(candidate_id)

        goals_by_skill = {goal.skill.normalized_name: goal for goal in goals}

        eligible_gaps = []

        for gap in skill_gaps.skill_gaps:
            normalized_name = gap.skill_name.strip().casefold()
            goal = goals_by_skill.get(normalized_name)

            if goal is None or goal.status == "completed":
                continue

            eligible_gaps.append((gap, goal))

        maximum_job_demand = max(
            (gap.jobs_requiring_skill for gap, _ in eligible_gaps),
            default=0,
        )

        items = []

        for gap, goal in eligible_gaps:
            score = self._calculate_opportunity_score(
                demand_percentage=gap.demand_percentage,
                priority=gap.priority,
                learning_status=goal.status,
                jobs_requiring_skill=gap.jobs_requiring_skill,
                maximum_job_demand=maximum_job_demand,
            )

            resource_response = self.resources.recommend_for_goal(
                candidate_id,
                goal.id,
            )

            available_resources = [
                resource
                for resource in resource_response.resources
                if resource.status != "completed"
            ][:3]

            reason = (
                f"{gap.skill_name} is required by "
                f"{gap.jobs_requiring_skill} analyzed jobs "
                f"({gap.demand_percentage:.1f}% demand). "
                f"It is a {gap.priority}-priority skill gap, "
                f"and your learning goal is currently {goal.status.replace('_', ' ')}."
            )

            items.append(
                NextSkillRecommendationItem(
                    skill_id=goal.skill_id,
                    skill_name=gap.skill_name,
                    priority=gap.priority,
                    stage=goal.stage,
                    jobs_requiring_skill=gap.jobs_requiring_skill,
                    demand_percentage=gap.demand_percentage,
                    estimated_hours=goal.estimated_hours,
                    learning_status=goal.status,
                    opportunity_score=score,
                    recommendation_reason=reason,
                    resources=available_resources,
                )
            )

        items.sort(
            key=lambda item: (
                -item.opportunity_score,
                -item.demand_percentage,
                -item.jobs_requiring_skill,
                item.estimated_hours,
                item.skill_name.casefold(),
            )
        )

        recommendations = items[:limit]

        return NextSkillRecommendationResponse(
            candidate_id=candidate_id,
            jobs_analyzed=skill_gaps.jobs_analyzed,
            total_recommendations=len(recommendations),
            recommendations=recommendations,
        )
