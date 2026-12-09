import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.learning_resource_skill import LearningResourceSkill


class LearningResource(Base):
    __tablename__ = "learning_resources"

    __table_args__ = (
        CheckConstraint(
            "resource_type IN ('course', 'tutorial', 'documentation', 'project')",
            name="ck_learning_resource_type",
        ),
        CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_learning_resource_difficulty",
        ),
        CheckConstraint(
            "cost_type IN ('free', 'paid')",
            name="ck_learning_resource_cost",
        ),
        CheckConstraint(
            "estimated_hours IS NULL OR estimated_hours > 0",
            name="ck_learning_resource_estimated_hours_positive",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    url: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
        unique=True,
    )

    provider: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    resource_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    difficulty: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    cost_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="free",
    )

    estimated_hours: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    skill_associations: Mapped[list["LearningResourceSkill"]] = relationship(
        back_populates="resource",
        cascade="all, delete-orphan",
    )
