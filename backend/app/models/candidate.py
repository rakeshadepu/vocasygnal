import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.candidate_learning_goal import CandidateLearningGoal
from app.models.job_application import JobApplication
from app.models.recommendation_feedback import RecommendationFeedback

if TYPE_CHECKING:
    from app.models.candidate_skill import CandidateSkill


class Candidate(Base):
    __tablename__ = "candidates"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    headline: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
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

    skills: Mapped[list["CandidateSkill"]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )

    feedback: Mapped[list["RecommendationFeedback"]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )

    learning_goals: Mapped[list["CandidateLearningGoal"]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )

    applications: Mapped[list["JobApplication"]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )
