import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.learning_resource import LearningResource
    from app.models.skill import Skill


class LearningResourceSkill(Base):
    __tablename__ = "learning_resource_skills"

    resource_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learning_resources.id", ondelete="CASCADE"),
        primary_key=True,
    )

    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    )

    resource: Mapped["LearningResource"] = relationship(
        back_populates="skill_associations",
    )

    skill: Mapped["Skill"] = relationship(
        back_populates="resource_associations",
    )
