import math
import uuid

from sqlalchemy.orm import Session

from app.repositories.recommendation_repository import (
    RecommendationRepository,
)
from app.schemas.job import (
    CandidateJobRecommendationResponse,
    JobRecommendationItem,
    JobRecommendationRequest,
    JobRecommendationResponse,
    JobResponse,
)
from app.skills.extractor import extract_skills


class NoRecognizedCandidateSkillsError(Exception):
    pass


class JobRecommendationService:
    def __init__(self, db: Session) -> None:
        self.repository = RecommendationRepository(db)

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

    def recommend_for_candidate(
        self,
        *,
        candidate_id: uuid.UUID,
        candidate_skills: list[str],
        location: str | None,
        employment_type: str | None,
        min_match: float,
        page: int,
        page_size: int,
    ) -> CandidateJobRecommendationResponse:
        candidate_skill_map = {
            skill.casefold(): skill for skill in candidate_skills if skill.strip()
        }

        if not candidate_skill_map:
            raise NoRecognizedCandidateSkillsError()

        candidate_skill_names = sorted(candidate_skill_map)
        normalized_candidate_skills = set(candidate_skill_names)

        jobs = self.repository.get_matching_jobs(
            candidate_skills=candidate_skill_names,
            location=location,
            employment_type=employment_type,
        )

        recommendations: list[JobRecommendationItem] = []

        for job in jobs:
            required_skill_map = {
                association.skill.normalized_name: association.skill.name
                for association in job.skills
            }

            required_skill_names = set(required_skill_map)

            if not required_skill_names:
                continue

            matched_names = required_skill_names & normalized_candidate_skills
            missing_names = required_skill_names - normalized_candidate_skills

            match_percentage = len(matched_names) / len(required_skill_names) * 100

            if match_percentage < min_match:
                continue

            recommendations.append(
                JobRecommendationItem(
                    job=JobResponse.model_validate(job),
                    match_percentage=round(match_percentage, 2),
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
        start = (page - 1) * page_size
        paginated_recommendations = recommendations[start : start + page_size]

        return CandidateJobRecommendationResponse(
            candidate_id=candidate_id,
            candidate_skills=sorted(candidate_skill_map.values()),
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size),
            items=paginated_recommendations,
        )
