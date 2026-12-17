"""add interview rounds and technical assessments

Revision ID: b4a0135b7feb
Revises: a91f6c2d8e40
Create Date: 2026-12-17 14:10:13.230234

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b4a0135b7feb"
down_revision: str | Sequence[str] | None = "a91f6c2d8e40"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "interview_rounds",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("application_id", sa.UUID(), nullable=False),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("interview_type", sa.String(length=30), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=True),
        sa.Column("location", sa.String(length=500), nullable=True),
        sa.Column("meeting_url", sa.String(length=2000), nullable=True),
        sa.Column("interviewer_name", sa.String(length=255), nullable=True),
        sa.Column("interviewer_email", sa.String(length=255), nullable=True),
        sa.Column("preparation_notes", sa.Text(), nullable=True),
        sa.Column("feedback", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("outcome", sa.String(length=30), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "interview_type IN "
            "('phone', 'video', 'onsite', 'technical', "
            "'behavioral', 'other')",
            name="ck_interview_type",
        ),
        sa.CheckConstraint(
            "outcome IN ('pending', 'positive', 'negative', 'needs_follow_up')",
            name="ck_interview_outcome",
        ),
        sa.CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled')",
            name="ck_interview_status",
        ),
        sa.CheckConstraint(
            "duration_minutes IS NULL OR duration_minutes BETWEEN 1 AND 1440",
            name="ck_interview_duration",
        ),
        sa.CheckConstraint(
            "round_number >= 1",
            name="ck_interview_round_number",
        ),
        sa.UniqueConstraint(
            "application_id",
            "round_number",
            name="uq_interview_application_round",
        ),
        sa.ForeignKeyConstraint(
            ["application_id"],
            ["job_applications.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_interview_rounds_application_id"),
        "interview_rounds",
        ["application_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_interview_rounds_scheduled_at"),
        "interview_rounds",
        ["scheduled_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_interview_rounds_status"),
        "interview_rounds",
        ["status"],
        unique=False,
    )

    op.create_table(
        "technical_assessments",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("application_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("assessment_type", sa.String(length=30), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=True),
        sa.Column("assessment_url", sa.String(length=2000), nullable=True),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("submission_url", sa.String(length=2000), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("result_notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "assessment_type IN "
            "('coding_test', 'take_home', 'technical', "
            "'case_study', 'other')",
            name="ck_assessment_type",
        ),
        sa.CheckConstraint(
            "status IN "
            "('pending', 'in_progress', 'submitted', "
            "'completed', 'overdue', 'cancelled')",
            name="ck_assessment_status",
        ),
        sa.ForeignKeyConstraint(
            ["application_id"],
            ["job_applications.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_technical_assessments_application_id"),
        "technical_assessments",
        ["application_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_technical_assessments_due_at"),
        "technical_assessments",
        ["due_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_technical_assessments_status"),
        "technical_assessments",
        ["status"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        op.f("ix_technical_assessments_status"),
        table_name="technical_assessments",
    )
    op.drop_index(
        op.f("ix_technical_assessments_due_at"),
        table_name="technical_assessments",
    )
    op.drop_index(
        op.f("ix_technical_assessments_application_id"),
        table_name="technical_assessments",
    )
    op.drop_table("technical_assessments")

    op.drop_index(
        op.f("ix_interview_rounds_status"),
        table_name="interview_rounds",
    )
    op.drop_index(
        op.f("ix_interview_rounds_scheduled_at"),
        table_name="interview_rounds",
    )
    op.drop_index(
        op.f("ix_interview_rounds_application_id"),
        table_name="interview_rounds",
    )
    op.drop_table("interview_rounds")
