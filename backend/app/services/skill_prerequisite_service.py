import uuid

from sqlalchemy.orm import Session

from app.models.skill_prerequisite import SkillPrerequisite
from app.repositories.skill_prerequisite_repository import (
    SkillPrerequisiteRepository,
)
from app.repositories.skill_repository import SkillRepository


class SkillNotFoundError(Exception):
    pass


class SkillPrerequisiteAlreadyExistsError(Exception):
    pass


class CircularSkillPrerequisiteError(Exception):
    pass


class SkillPrerequisiteService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.prerequisites = SkillPrerequisiteRepository(db)
        self.skills = SkillRepository(db)

    def _creates_cycle(
        self,
        *,
        skill_id: uuid.UUID,
        prerequisite_skill_id: uuid.UUID,
    ) -> bool:
        visited: set[uuid.UUID] = set()
        stack = [prerequisite_skill_id]

        while stack:
            current_skill_id = stack.pop()

            if current_skill_id == skill_id:
                return True

            if current_skill_id in visited:
                continue

            visited.add(current_skill_id)

            dependencies = self.prerequisites.get_prerequisites(current_skill_id)

            stack.extend(
                dependency.prerequisite_skill_id for dependency in dependencies
            )

        return False

    def create_prerequisite(
        self,
        *,
        skill_id: uuid.UUID,
        prerequisite_skill_id: uuid.UUID,
    ) -> SkillPrerequisite:
        if skill_id == prerequisite_skill_id:
            raise CircularSkillPrerequisiteError(
                "A skill cannot be its own prerequisite."
            )

        skills = self.skills.get_by_ids([skill_id, prerequisite_skill_id])

        if len(skills) != 2:
            raise SkillNotFoundError("One or both skills do not exist.")

        existing = self.prerequisites.get_by_pair(
            skill_id=skill_id,
            prerequisite_skill_id=prerequisite_skill_id,
        )

        if existing is not None:
            raise SkillPrerequisiteAlreadyExistsError(
                "This prerequisite relationship already exists."
            )

        if self._creates_cycle(
            skill_id=skill_id,
            prerequisite_skill_id=prerequisite_skill_id,
        ):
            raise CircularSkillPrerequisiteError(
                "This relationship would create a circular dependency."
            )

        try:
            relationship = self.prerequisites.create(
                skill_id=skill_id,
                prerequisite_skill_id=prerequisite_skill_id,
            )
            self.db.commit()
            return relationship
        except Exception:
            self.db.rollback()
            raise

    def get_all_prerequisites(self) -> list[SkillPrerequisite]:
        return self.prerequisites.get_all()

    def get_skill_prerequisites(
        self,
        skill_id: uuid.UUID,
    ) -> list[SkillPrerequisite]:
        if not self.skills.get_by_ids([skill_id]):
            raise SkillNotFoundError("Skill not found.")

        return self.prerequisites.get_prerequisites(skill_id)

    def delete_prerequisite(
        self,
        *,
        skill_id: uuid.UUID,
        prerequisite_skill_id: uuid.UUID,
    ) -> bool:
        try:
            deleted = self.prerequisites.delete(
                skill_id=skill_id,
                prerequisite_skill_id=prerequisite_skill_id,
            )

            if deleted:
                self.db.commit()
            else:
                self.db.rollback()

            return deleted
        except Exception:
            self.db.rollback()
            raise
