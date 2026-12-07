"""add recommendation feedback

Revision ID: b28b0ccd87ba
Revises: c347c1ce3a26
Create Date: 2026-12-07 01:04:01.578833

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b28b0ccd87ba"
down_revision: str | Sequence[str] | None = "c347c1ce3a26"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "recommendation_feedback",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("candidate_id", sa.UUID(), nullable=False),
        sa.Column("job_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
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
            "status IN ('interested', 'not_interested', 'saved', 'applied')",
            name="ck_recommendation_feedback_status",
        ),
        sa.ForeignKeyConstraint(
            ["candidate_id"], ["candidates.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "candidate_id",
            "job_id",
            name="uq_recommendation_feedback_candidate_job",
        ),
    )
    op.create_index(
        op.f("ix_recommendation_feedback_candidate_id"),
        "recommendation_feedback",
        ["candidate_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_recommendation_feedback_job_id"),
        "recommendation_feedback",
        ["job_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        op.f("ix_recommendation_feedback_job_id"),
        table_name="recommendation_feedback",
    )
    op.drop_index(
        op.f("ix_recommendation_feedback_candidate_id"),
        table_name="recommendation_feedback",
    )
    op.drop_table("recommendation_feedback")
