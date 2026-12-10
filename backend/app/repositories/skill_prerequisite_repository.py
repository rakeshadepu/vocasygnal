import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.skill_prerequisite import SkillPrerequisite


class SkillPrerequisiteRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_prerequisites(
        self,
        skill_id: uuid.UUID,
    ) -> list[SkillPrerequisite]:
        statement = (
            select(SkillPrerequisite)
            .options(
                joinedload(SkillPrerequisite.skill),
                joinedload(SkillPrerequisite.prerequisite_skill),
            )
            .where(SkillPrerequisite.skill_id == skill_id)
            .order_by(SkillPrerequisite.created_at)
        )

        return list(self.db.scalars(statement).all())

    def get_dependents(
        self,
        prerequisite_skill_id: uuid.UUID,
    ) -> list[SkillPrerequisite]:
        statement = (
            select(SkillPrerequisite)
            .where(SkillPrerequisite.prerequisite_skill_id == prerequisite_skill_id)
            .order_by(SkillPrerequisite.created_at)
        )

        return list(self.db.scalars(statement).all())

    def get_all(self) -> list[SkillPrerequisite]:
        statement = (
            select(SkillPrerequisite)
            .options(
                joinedload(SkillPrerequisite.skill),
                joinedload(SkillPrerequisite.prerequisite_skill),
            )
            .order_by(
                SkillPrerequisite.skill_id,
                SkillPrerequisite.prerequisite_skill_id,
            )
        )

        return list(self.db.scalars(statement).all())

    def create(
        self,
        *,
        skill_id: uuid.UUID,
        prerequisite_skill_id: uuid.UUID,
    ) -> SkillPrerequisite:
        relationship = SkillPrerequisite(
            skill_id=skill_id,
            prerequisite_skill_id=prerequisite_skill_id,
        )

        self.db.add(relationship)
        self.db.flush()

        return relationship

    def delete(
        self,
        *,
        skill_id: uuid.UUID,
        prerequisite_skill_id: uuid.UUID,
    ) -> bool:
        statement = select(SkillPrerequisite).where(
            SkillPrerequisite.skill_id == skill_id,
            SkillPrerequisite.prerequisite_skill_id == prerequisite_skill_id,
        )

        relationship = self.db.scalar(statement)

        if relationship is None:
            return False

        self.db.delete(relationship)
        self.db.flush()

        return True

    def get_by_pair(
        self,
        *,
        skill_id: uuid.UUID,
        prerequisite_skill_id: uuid.UUID,
    ) -> SkillPrerequisite | None:
        statement = select(SkillPrerequisite).where(
            SkillPrerequisite.skill_id == skill_id,
            SkillPrerequisite.prerequisite_skill_id == prerequisite_skill_id,
        )

        return self.db.scalar(statement)
