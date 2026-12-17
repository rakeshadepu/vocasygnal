"""add application status history

Revision ID: a91f6c2d8e40
Revises: 7c91a2e4b630
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a91f6c2d8e40"
down_revision: str | Sequence[str] | None = "7c91a2e4b630"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "application_status_history",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("application_id", sa.UUID(), nullable=False),
        sa.Column("previous_status", sa.String(length=30), nullable=True),
        sa.Column("new_status", sa.String(length=30), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "previous_status IS NULL OR previous_status IN "
            "('applied', 'assessment', 'interview', 'offer', 'rejected', 'withdrawn')",
            name="ck_application_history_previous_status",
        ),
        sa.CheckConstraint(
            "new_status IN "
            "('applied', 'assessment', 'interview', 'offer', 'rejected', 'withdrawn')",
            name="ck_application_history_new_status",
        ),
        sa.ForeignKeyConstraint(
            ["application_id"],
            ["job_applications.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_application_status_history_application_id",
        "application_status_history",
        ["application_id"],
    )
    op.create_index(
        "ix_application_status_history_created_at",
        "application_status_history",
        ["created_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_application_status_history_created_at",
        table_name="application_status_history",
    )
    op.drop_index(
        "ix_application_status_history_application_id",
        table_name="application_status_history",
    )
    op.drop_table("application_status_history")
