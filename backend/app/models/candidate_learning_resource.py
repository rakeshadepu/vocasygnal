import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.candidate_learning_goal import CandidateLearningGoal
    from app.models.learning_resource import LearningResource


class CandidateLearningResource(Base):
    __tablename__ = "candidate_learning_resources"

    __table_args__ = (
        UniqueConstraint(
            "goal_id",
            "resource_id",
            name="uq_candidate_learning_goal_resource",
        ),
        CheckConstraint(
            "status IN ('planned', 'in_progress', 'completed')",
            name="ck_candidate_learning_resource_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    goal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidate_learning_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    resource_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learning_resources.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="planned",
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

    goal: Mapped["CandidateLearningGoal"] = relationship(
        back_populates="resource_progress",
    )

    resource: Mapped["LearningResource"] = relationship()
