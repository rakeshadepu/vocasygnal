import heapq
import math
import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.candidate_skill import CandidateSkill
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
from app.skills.extractor import extract_skills


class NoRecognizedCandidateSkillsError(Exception):
    pass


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

    def recommend_for_candidate(
        self,
        *,
        candidate_id: uuid.UUID,
        candidate_skills: list[CandidateSkill],
        location: str | None,
        employment_type: str | None,
        min_match: float,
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

        jobs = [
            job
            for job in jobs
            if feedback_by_job.get(job.id) not in {"not_interested", "applied"}
        ]

        top_recommendations: list[
            tuple[float, float, int, datetime, int, JobRecommendationItem]
        ] = []

        total = 0
        max_results = page * page_size

        for job in jobs:
            required_skill_map = {
                association.skill.normalized_name: association
                for association in job.skills
            }

            if not required_skill_map:
                continue

            total_requirement_weight = sum(
                self._requirement_weight(association.confidence)
                for association in required_skill_map.values()
            )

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
                experience_score = self._experience_score(
                    candidate_skill.years_experience
                )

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

            if total_requirement_weight == 0:
                continue

            match_percentage = total_weighted_score / total_requirement_weight * 100

            if match_percentage < min_match:
                continue

            feedback_status = feedback_by_job.get(job.id)
            feedback_boost = self._feedback_boost(feedback_status)

            personalization_score = min(
                100.0,
                match_percentage + feedback_boost,
            )

            personalization_reason = self._feedback_reason(feedback_status)

            recommendation = JobRecommendationItem(
                job=JobResponse.model_validate(job),
                match_percentage=round(match_percentage, 2),
                personalization_score=round(personalization_score, 2),
                personalization_reason=personalization_reason,
                matched_skills=sorted(matched_names),
                missing_skills=sorted(missing_names),
                skill_score_breakdown=breakdown,
            )

            ranking_key = (
                recommendation.personalization_score,
                recommendation.match_percentage,
                len(recommendation.matched_skills),
                recommendation.job.created_at,
            )

            total += 1

            heap_entry = (
                ranking_key[0],
                ranking_key[1],
                ranking_key[2],
                ranking_key[3],
                -total,
                recommendation,
            )

            if len(top_recommendations) < max_results:
                heapq.heappush(top_recommendations, heap_entry)
            else:
                heapq.heappushpop(top_recommendations, heap_entry)

        ranked_recommendations = sorted(
            top_recommendations,
            key=lambda item: item[:5],
            reverse=True,
        )

        start = (page - 1) * page_size

        paginated_recommendations = [
            item[5] for item in ranked_recommendations[start : start + page_size]
        ]

        return CandidateJobRecommendationResponse(
            candidate_id=candidate_id,
            candidate_skills=sorted(item.skill.name for item in candidate_skills),
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size),
            items=paginated_recommendations,
        )
