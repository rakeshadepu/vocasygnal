import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"

    __table_args__ = (
        CheckConstraint(
            "previous_status IS NULL OR previous_status IN "
            "('applied', 'assessment', 'interview', 'offer', 'rejected', 'withdrawn')",
            name="ck_application_history_previous_status",
        ),
        CheckConstraint(
            "new_status IN "
            "('applied', 'assessment', 'interview', 'offer', 'rejected', 'withdrawn')",
            name="ck_application_history_new_status",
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

    previous_status: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    new_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )
