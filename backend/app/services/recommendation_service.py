from sqlalchemy.orm import Session

from app.repositories.recommendation_repository import (
    RecommendationRepository,
)
from app.schemas.job import (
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
