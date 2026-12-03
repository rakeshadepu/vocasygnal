from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.job_skill import JobSkill
from app.repositories.skill_repository import SkillRepository
from app.skills.catalog import SKILL_CATALOG
from app.skills.extractor import extract_skills


class SkillService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.skills = SkillRepository(db)

    def extract_and_attach(self, job: Job) -> list[str]:
        extracted_names = extract_skills(job.description)

        for skill_name in extracted_names:
            normalized_name = skill_name.casefold()

            skill = self.skills.get_by_normalized_name(normalized_name)

            if skill is None:
                metadata = SKILL_CATALOG[skill_name]
                category = metadata["category"]

                if not isinstance(category, str):
                    category = None

                skill = self.skills.create(
                    name=skill_name,
                    category=category,
                )

            existing_association = self.db.scalar(
                select(JobSkill).where(
                    JobSkill.job_id == job.id,
                    JobSkill.skill_id == skill.id,
                )
            )

            if existing_association is None:
                self.db.add(
                    JobSkill(
                        job_id=job.id,
                        skill_id=skill.id,
                        confidence=1.0,
                        extraction_method="dictionary",
                    )
                )

        self.db.flush()

        return extracted_names
