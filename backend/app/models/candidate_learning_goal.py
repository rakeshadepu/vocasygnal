import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.candidate_learning_milestone import (
    CandidateLearningMilestone,
)

if TYPE_CHECKING:
    from app.models.candidate import Candidate
    from app.models.candidate_learning_resource import CandidateLearningResource
    from app.models.skill import Skill


class CandidateLearningGoal(Base):
    __tablename__ = "candidate_learning_goals"

    __table_args__ = (
        UniqueConstraint(
            "candidate_id",
            "skill_id",
            name="uq_candidate_learning_goal",
        ),
        CheckConstraint(
            "status IN ('planned', 'in_progress', 'completed')",
            name="ck_candidate_learning_goal_status",
        ),
        CheckConstraint(
            "estimated_hours > 0",
            name="ck_candidate_learning_goal_hours",
        ),
    )

    @property
    def skill_name(self) -> str:
        return self.skill.name

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    candidate_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        nullable=False,
    )

    stage: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    estimated_hours: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    jobs_requiring_skill: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    demand_percentage: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="planned",
    )

    resource_progress: Mapped[list["CandidateLearningResource"]] = relationship(
        back_populates="goal",
        cascade="all, delete-orphan",
    )

    milestones: Mapped[list["CandidateLearningMilestone"]] = relationship(
        back_populates="goal",
        cascade="all, delete-orphan",
        order_by="CandidateLearningMilestone.created_at",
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

    candidate: Mapped["Candidate"] = relationship(
        back_populates="learning_goals",
    )

    skill: Mapped["Skill"] = relationship()
