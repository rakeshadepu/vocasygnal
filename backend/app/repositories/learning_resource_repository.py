from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.learning_resource import LearningResource
from app.models.learning_resource_skill import LearningResourceSkill


class LearningResourceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, resource: LearningResource) -> LearningResource:
        self.db.add(resource)
        self.db.flush()
        self.db.refresh(resource)
        return resource

    def get_by_id(self, resource_id: UUID) -> LearningResource | None:
        statement = (
            select(LearningResource)
            .where(LearningResource.id == resource_id)
            .options(
                selectinload(LearningResource.skill_associations).selectinload(
                    LearningResourceSkill.skill
                )
            )
        )
        return self.db.scalar(statement)

    def get_by_url(self, url: str) -> LearningResource | None:
        statement = select(LearningResource).where(LearningResource.url == url)
        return self.db.scalar(statement)

    def get_by_skill_ids(
        self,
        skill_ids: list[UUID],
    ) -> list[LearningResource]:
        if not skill_ids:
            return []

        statement = (
            select(LearningResource)
            .join(
                LearningResourceSkill,
                LearningResourceSkill.resource_id == LearningResource.id,
            )
            .where(LearningResourceSkill.skill_id.in_(skill_ids))
            .options(
                selectinload(LearningResource.skill_associations).selectinload(
                    LearningResourceSkill.skill
                )
            )
            .distinct()
            .order_by(LearningResource.title.asc())
        )
        return list(self.db.scalars(statement).all())

    def get_all(
        self,
        resource_type: str | None = None,
        difficulty: str | None = None,
        cost_type: str | None = None,
    ) -> list[LearningResource]:
        statement = select(LearningResource).options(
            selectinload(LearningResource.skill_associations).selectinload(
                LearningResourceSkill.skill
            )
        )

        if resource_type:
            statement = statement.where(LearningResource.resource_type == resource_type)

        if difficulty:
            statement = statement.where(LearningResource.difficulty == difficulty)

        if cost_type:
            statement = statement.where(LearningResource.cost_type == cost_type)

        statement = statement.order_by(LearningResource.title.asc())
        return list(self.db.scalars(statement).all())
