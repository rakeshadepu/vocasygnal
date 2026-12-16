import math
import uuid
from typing import TypedDict

from sqlalchemy.orm import Session

from app.models.candidate_skill import CandidateSkill
from app.models.job import Job
from app.repositories.recommendation_feedback_repository import (
    RecommendationFeedbackRepository,
)
from app.repositories.recommendation_repository import (
    RecommendationRepository,
)
from app.schemas.job import (
    CandidateJobRecommendationResponse,
    JobRecommendationItem,
    JobRecommendationRequest,
    JobRecommendationResponse,
    JobResponse,
    SkillScoreBreakdown,
)
from app.schemas.recommendation_explanation import (
    RecommendationExplanationResponse,
    RecommendationPersonalizationExplanation,
)
from app.schemas.skill_gap import (
    CandidateSkillGapResponse,
    SkillGapItem,
)
from app.skills.extractor import extract_skills


class NoRecognizedCandidateSkillsError(Exception):
    pass


class SkillGapAggregate(TypedDict):
    count: int
    example_jobs: list[JobResponse]


class JobRecommendationService:
    def __init__(self, db: Session) -> None:
        self.repository = RecommendationRepository(db)
        self.feedback_repository = RecommendationFeedbackRepository(db)

    def recommend_jobs(
        self,
        data: JobRecommendationRequest,
    ) -> JobRecommendationResponse:
        candidate_skill_map: dict[str, str] = {}

        for skill_input in data.candidate_skills:
            if not skill_input.strip():
                continue

            extracted = extract_skills(skill_input)

            for skill in extracted:
                candidate_skill_map[skill.casefold()] = skill

        if not candidate_skill_map:
            raise NoRecognizedCandidateSkillsError()

        candidate_skill_names = sorted(candidate_skill_map)
        candidate_skills = sorted(candidate_skill_map.values())

        jobs = self.repository.get_matching_jobs(
            candidate_skills=candidate_skill_names,
            location=data.location,
            employment_type=data.employment_type,
        )

        recommendations: list[JobRecommendationItem] = []

        for job in jobs:
            required_skill_map = {
                association.skill.normalized_name: association.skill.name
                for association in job.skills
            }

            required_skill_names = set(required_skill_map)
            matched_names = required_skill_names & set(candidate_skill_names)
            missing_names = required_skill_names - set(candidate_skill_names)

            if not required_skill_names:
                continue

            match_percentage = len(matched_names) / len(required_skill_names) * 100

            recommendations.append(
                JobRecommendationItem(
                    job=JobResponse.model_validate(job),
                    match_percentage=round(match_percentage, 2),
                    personalization_score=round(match_percentage, 2),
                    personalization_reason=None,
                    matched_skills=sorted(
                        required_skill_map[name] for name in matched_names
                    ),
                    missing_skills=sorted(
                        required_skill_map[name] for name in missing_names
                    ),
                )
            )

        recommendations.sort(
            key=lambda item: (
                item.match_percentage,
                len(item.matched_skills),
                item.job.created_at,
            ),
            reverse=True,
        )

        total = len(recommendations)
        recommendations = recommendations[: data.limit]

        return JobRecommendationResponse(
            candidate_skills=candidate_skills,
            total=total,
            items=recommendations,
        )

    @staticmethod
    def _proficiency_score(proficiency: str) -> float:
        scores = {
            "beginner": 0.40,
            "intermediate": 0.65,
            "advanced": 0.85,
            "expert": 1.00,
        }
        return scores.get(proficiency.casefold(), 0.50)

    @staticmethod
    def _experience_score(years_experience: float | None) -> float:
        if years_experience is None:
            return 0.50

        return min(years_experience / 3.0, 1.0)

    @staticmethod
    def _requirement_weight(confidence: float | None) -> float:
        if confidence is None:
            return 1.0

        normalized_confidence = max(0.0, min(confidence, 1.0))
        return 1.0 + normalized_confidence

    @staticmethod
    def _feedback_boost(status: str | None) -> float:
        if status is None:
            return 0.0

        boosts = {
            "interested": 5.0,
            "saved": 10.0,
        }
        return boosts.get(status, 0.0)

    @staticmethod
    def _feedback_reason(status: str | None) -> str | None:
        if status is None:
            return None

        reasons = {
            "interested": "You expressed interest in this job",
            "saved": "You saved this job",
        }
        return reasons.get(status)

    def _calculate_candidate_job_match(
        self,
        *,
        job: Job,
        candidate_skill_map: dict[str, CandidateSkill],
    ) -> JobRecommendationItem | None:
        required_skill_map = {
            association.skill.normalized_name: association for association in job.skills
        }

        if not required_skill_map:
            return None

        total_requirement_weight = sum(
            self._requirement_weight(association.confidence)
            for association in required_skill_map.values()
        )

        if total_requirement_weight == 0:
            return None

        total_weighted_score = 0.0
        matched_names: list[str] = []
        missing_names: list[str] = []
        breakdown: list[SkillScoreBreakdown] = []

        for normalized_name, association in required_skill_map.items():
            skill = association.skill
            requirement_weight = self._requirement_weight(association.confidence)

            candidate_skill = candidate_skill_map.get(normalized_name)

            if candidate_skill is None:
                missing_names.append(skill.name)

                breakdown.append(
                    SkillScoreBreakdown(
                        skill_name=skill.name,
                        matched=False,
                        proficiency=None,
                        years_experience=None,
                        proficiency_score=0.0,
                        experience_score=0.0,
                        requirement_weight=round(requirement_weight, 3),
                        contribution_percentage=0.0,
                    )
                )
                continue

            matched_names.append(skill.name)

            proficiency_score = self._proficiency_score(candidate_skill.proficiency)
            experience_score = self._experience_score(candidate_skill.years_experience)

            readiness_score = 0.70 * proficiency_score + 0.30 * experience_score
            weighted_contribution = readiness_score * requirement_weight
            total_weighted_score += weighted_contribution

            breakdown.append(
                SkillScoreBreakdown(
                    skill_name=skill.name,
                    matched=True,
                    proficiency=candidate_skill.proficiency,
                    years_experience=candidate_skill.years_experience,
                    proficiency_score=round(proficiency_score * 100, 2),
                    experience_score=round(experience_score * 100, 2),
                    requirement_weight=round(requirement_weight, 3),
                    contribution_percentage=round(
                        weighted_contribution / total_requirement_weight * 100,
                        2,
                    ),
                )
            )

        match_percentage = total_weighted_score / total_requirement_weight * 100

        return JobRecommendationItem(
            job=JobResponse.model_validate(job),
            match_percentage=round(match_percentage, 2),
            personalization_score=round(match_percentage, 2),
            personalization_reason=None,
            matched_skills=sorted(matched_names),
            missing_skills=sorted(missing_names),
            skill_score_breakdown=breakdown,
        )

    def explain_candidate_job(
        self,
        *,
        candidate_id: uuid.UUID,
        candidate_skills: list[CandidateSkill],
        job_id: uuid.UUID,
    ) -> RecommendationExplanationResponse | None:
        candidate_skill_map = {
            item.skill.normalized_name: item
            for item in candidate_skills
            if item.skill.name.strip()
        }

        if not candidate_skill_map:
            raise NoRecognizedCandidateSkillsError()

        job = self.repository.get_job_with_skills(job_id)

        if job is None:
            return None

        recommendation = self._calculate_candidate_job_match(
            job=job,
            candidate_skill_map=candidate_skill_map,
        )

        if recommendation is None:
            return None

        feedback = self.feedback_repository.get_by_candidate_and_job(
            candidate_id,
            job_id,
        )

        feedback_status = feedback.status if feedback else None

        feedback_boost = self._feedback_boost(feedback_status)

        personalization_score = round(
            min(100.0, recommendation.match_percentage + feedback_boost),
            2,
        )

        excluded = feedback_status in {"not_interested", "applied"}

        exclusion_reasons = {
            "not_interested": "You marked this job as not interested.",
            "applied": "You have already applied for this job.",
        }

        exclusion_reason = (
            exclusion_reasons.get(feedback_status)
            if feedback_status is not None
            else None
        )

        if excluded and exclusion_reason is not None:
            summary = exclusion_reason
        elif recommendation.match_percentage >= 80:
            summary = "Strong match based on your skills, proficiency, and experience."
        elif recommendation.match_percentage >= 50:
            summary = "Moderate match. Some required skills or experience are missing."
        else:
            summary = "Low match. Consider developing the missing skills."

        return RecommendationExplanationResponse(
            candidate_id=candidate_id,
            job=JobResponse.model_validate(job),
            match_percentage=recommendation.match_percentage,
            personalization_score=personalization_score,
            summary=summary,
            matched_skills=recommendation.matched_skills,
            missing_skills=recommendation.missing_skills,
            skill_score_breakdown=recommendation.skill_score_breakdown,
            scoring_method=(
                "Each matched skill uses 70% proficiency and 30% experience. "
                "The resulting readiness score is multiplied by the job "
                "requirement weight. Missing skills contribute zero."
            ),
            personalization=RecommendationPersonalizationExplanation(
                feedback_status=feedback_status,
                feedback_boost=feedback_boost,
                base_match_score=recommendation.match_percentage,
                final_personalization_score=personalization_score,
                reason=self._feedback_reason(feedback_status),
                excluded_from_recommendations=excluded,
                exclusion_reason=exclusion_reason,
            ),
        )

    def recommend_for_candidate(
        self,
        *,
        candidate_id: uuid.UUID,
        candidate_skills: list[CandidateSkill],
        location: str | None,
        employment_type: str | None,
        min_match: float,
        sort_by: str = "relevance",
        page: int,
        page_size: int,
    ) -> CandidateJobRecommendationResponse:
        candidate_skill_map = {
            item.skill.normalized_name: item
            for item in candidate_skills
            if item.skill.name.strip()
        }

        if not candidate_skill_map:
            raise NoRecognizedCandidateSkillsError()

        candidate_skill_names = sorted(candidate_skill_map)

        jobs = self.repository.get_matching_jobs(
            candidate_skills=candidate_skill_names,
            location=location,
            employment_type=employment_type,
        )

        feedback_records = self.feedback_repository.get_by_candidate_and_jobs(
            candidate_id,
            [job.id for job in jobs],
        )

        feedback_by_job = {
            feedback.job_id: feedback.status for feedback in feedback_records
        }

        recommendations: list[JobRecommendationItem] = []

        for job in jobs:
            if feedback_by_job.get(job.id) in {"not_interested", "applied"}:
                continue

            recommendation = self._calculate_candidate_job_match(
                job=job,
                candidate_skill_map=candidate_skill_map,
            )

            if recommendation is None:
                continue

            if recommendation.match_percentage < min_match:
                continue

            feedback_status = feedback_by_job.get(job.id)
            feedback_boost = self._feedback_boost(feedback_status)

            recommendation.personalization_score = round(
                min(100.0, recommendation.match_percentage + feedback_boost),
                2,
            )

            recommendation.personalization_reason = self._feedback_reason(
                feedback_status
            )

            recommendations.append(recommendation)

        # Stable tie-breaking for consistent pagination.
        recommendations.sort(key=lambda item: str(item.job.id))

        if sort_by == "match_desc":
            recommendations.sort(
                key=lambda item: (
                    item.match_percentage,
                    item.personalization_score,
                ),
                reverse=True,
            )

        elif sort_by == "match_asc":
            recommendations.sort(
                key=lambda item: (
                    item.match_percentage,
                    item.personalization_score,
                )
            )

        elif sort_by in {"date_desc", "date_asc"}:
            dated = [item for item in recommendations if item.job.posted_at is not None]

            undated = [item for item in recommendations if item.job.posted_at is None]

            dated.sort(
                key=lambda item: (
                    item.job.posted_at.timestamp()
                    if item.job.posted_at is not None
                    else 0.0
                ),
                reverse=sort_by == "date_desc",
            )

            # Jobs without a posting date always remain at the end.
            recommendations = dated + undated

        else:
            # Preserve the existing personalized relevance ranking.
            recommendations.sort(
                key=lambda item: (
                    item.personalization_score,
                    item.match_percentage,
                    len(item.matched_skills),
                    item.job.created_at,
                ),
                reverse=True,
            )

        total = len(recommendations)

        start = (page - 1) * page_size
        paginated_recommendations = recommendations[start : start + page_size]

        return CandidateJobRecommendationResponse(
            candidate_id=candidate_id,
            candidate_skills=sorted(item.skill.name for item in candidate_skills),
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size),
            items=paginated_recommendations,
        )

    def analyze_candidate_skill_gaps(
        self,
        *,
        candidate_id: uuid.UUID,
        candidate_skills: list[CandidateSkill],
        location: str | None,
        employment_type: str | None,
        min_match: float,
    ) -> CandidateSkillGapResponse:
        candidate_skill_map = {
            item.skill.normalized_name: item
            for item in candidate_skills
            if item.skill.name.strip()
        }

        if not candidate_skill_map:
            raise NoRecognizedCandidateSkillsError()

        jobs = self.repository.get_matching_jobs(
            candidate_skills=sorted(candidate_skill_map),
            location=location,
            employment_type=employment_type,
        )

        feedback_records = self.feedback_repository.get_by_candidate_and_jobs(
            candidate_id,
            [job.id for job in jobs],
        )

        feedback_by_job = {
            feedback.job_id: feedback.status for feedback in feedback_records
        }

        skill_gap_data: dict[str, SkillGapAggregate] = {}
        jobs_analyzed = 0

        for job in jobs:
            if feedback_by_job.get(job.id) in {"not_interested", "applied"}:
                continue

            recommendation = self._calculate_candidate_job_match(
                job=job,
                candidate_skill_map=candidate_skill_map,
            )

            if recommendation is None:
                continue

            if recommendation.match_percentage < min_match:
                continue

            jobs_analyzed += 1

            for skill in recommendation.missing_skills:
                if skill not in skill_gap_data:
                    skill_gap_data[skill] = {
                        "count": 0,
                        "example_jobs": [],
                    }

                skill_gap_data[skill]["count"] += 1

                if len(skill_gap_data[skill]["example_jobs"]) < 3:
                    skill_gap_data[skill]["example_jobs"].append(
                        JobResponse.model_validate(job)
                    )

        skill_gaps = []

        for skill_name, data in skill_gap_data.items():
            count = data["count"]
            demand_percentage = round(count / jobs_analyzed * 100, 2)

            if demand_percentage >= 60:
                priority = "high"
            elif demand_percentage >= 30:
                priority = "medium"
            else:
                priority = "low"

            skill_gaps.append(
                SkillGapItem(
                    skill_name=skill_name,
                    jobs_requiring_skill=count,
                    demand_percentage=demand_percentage,
                    priority=priority,
                    example_jobs=data["example_jobs"],
                )
            )

        skill_gaps.sort(
            key=lambda item: (
                item.jobs_requiring_skill,
                item.demand_percentage,
                item.skill_name.casefold(),
            ),
            reverse=True,
        )

        return CandidateSkillGapResponse(
            candidate_id=candidate_id,
            candidate_skills=sorted(item.skill.name for item in candidate_skills),
            jobs_analyzed=jobs_analyzed,
            skill_gaps=skill_gaps,
        )
