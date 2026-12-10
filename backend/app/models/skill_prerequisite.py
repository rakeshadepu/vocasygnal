import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.skill import Skill


class SkillPrerequisite(Base):
    __tablename__ = "skill_prerequisites"

    __table_args__ = (
        CheckConstraint(
            "skill_id != prerequisite_skill_id",
            name="ck_skill_prerequisite_not_self",
        ),
    )

    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    )

    prerequisite_skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    skill: Mapped["Skill"] = relationship(
        foreign_keys=[skill_id],
        back_populates="prerequisite_associations",
    )

    prerequisite_skill: Mapped["Skill"] = relationship(
        foreign_keys=[prerequisite_skill_id],
        back_populates="dependent_associations",
    )
