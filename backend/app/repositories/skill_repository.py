from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.skill import Skill


class SkillRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_normalized_name(
        self,
        normalized_name: str,
    ) -> Skill | None:
        statement = select(Skill).where(Skill.normalized_name == normalized_name)

        return self.db.scalar(statement)

    def create(
        self,
        *,
        name: str,
        category: str | None = None,
    ) -> Skill:
        skill = Skill(
            name=name,
            normalized_name=name.strip().casefold(),
            category=category,
        )

        self.db.add(skill)
        self.db.flush()

        return skill
