import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.job_application import JobApplication


class InterviewRound(Base):
    __tablename__ = "interview_rounds"

    __table_args__ = (
        CheckConstraint(
            "round_number >= 1",
            name="ck_interview_round_number",
        ),
        CheckConstraint(
            "duration_minutes IS NULL OR duration_minutes BETWEEN 1 AND 1440",
            name="ck_interview_duration",
        ),
        CheckConstraint(
            "interview_type IN "
            "('phone', 'video', 'onsite', 'technical', 'behavioral', 'other')",
            name="ck_interview_type",
        ),
        CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled')",
            name="ck_interview_status",
        ),
        CheckConstraint(
            "outcome IN ('pending', 'positive', 'negative', 'needs_follow_up')",
            name="ck_interview_outcome",
        ),
        UniqueConstraint(
            "application_id",
            "round_number",
            name="uq_interview_application_round",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    application_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("job_applications.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    round_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    interview_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    duration_minutes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    meeting_url: Mapped[str | None] = mapped_column(
        String(2000),
        nullable=True,
    )

    interviewer_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    interviewer_email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    preparation_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    feedback: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="scheduled",
        index=True,
    )

    outcome: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending",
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

    application: Mapped["JobApplication"] = relationship(
        back_populates="interviews",
    )
