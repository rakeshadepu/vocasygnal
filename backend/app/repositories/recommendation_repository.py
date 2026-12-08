import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.job import Job
from app.models.job_skill import JobSkill
from app.models.skill import Skill


class RecommendationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_job_with_skills(self, job_id: uuid.UUID) -> Job | None:
        statement = (
            select(Job)
            .where(Job.id == job_id)
            .options(selectinload(Job.skills).joinedload(JobSkill.skill))
        )

        return self.db.scalar(statement)

    def get_matching_jobs(
        self,
        candidate_skills: list[str],
        location: str | None = None,
        employment_type: str | None = None,
    ) -> list[Job]:
        matching_skill_exists = (
            select(JobSkill.id)
            .join(Skill, Skill.id == JobSkill.skill_id)
            .where(
                JobSkill.job_id == Job.id,
                Skill.normalized_name.in_(candidate_skills),
            )
            .exists()
        )

        statement = (
            select(Job)
            .where(matching_skill_exists)
            .options(
                selectinload(Job.skills).joinedload(JobSkill.skill),
            )
        )

        if location:
            statement = statement.where(Job.location.ilike(f"%{location}%"))

        if employment_type:
            statement = statement.where(
                Job.employment_type.ilike(f"%{employment_type}%")
            )

        statement = statement.order_by(Job.created_at.desc())

        return list(self.db.scalars(statement).unique().all())
