"""add job applications

Revision ID: 7c91a2e4b630
Revises: 4d72d6e5f155
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "7c91a2e4b630"
down_revision: str | Sequence[str] | None = "4d72d6e5f155"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "job_applications",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("candidate_id", sa.UUID(), nullable=False),
        sa.Column("job_id", sa.UUID(), nullable=False),
        sa.Column(
            "status",
            sa.String(length=30),
            nullable=False,
            server_default="applied",
        ),
        sa.Column("application_date", sa.Date(), nullable=False),
        sa.Column("follow_up_date", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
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
            "status IN ('applied', 'assessment', 'interview', "
            "'offer', 'rejected', 'withdrawn')",
            name="ck_job_application_status",
        ),
        sa.ForeignKeyConstraint(
            ["candidate_id"],
            ["candidates.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["job_id"],
            ["jobs.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "candidate_id",
            "job_id",
            name="uq_job_application_candidate_job",
        ),
    )

    op.create_index(
        "ix_job_applications_candidate_id",
        "job_applications",
        ["candidate_id"],
    )
    op.create_index(
        "ix_job_applications_job_id",
        "job_applications",
        ["job_id"],
    )
    op.create_index(
        "ix_job_applications_status",
        "job_applications",
        ["status"],
    )
    op.create_index(
        "ix_job_applications_application_date",
        "job_applications",
        ["application_date"],
    )
    op.create_index(
        "ix_job_applications_follow_up_date",
        "job_applications",
        ["follow_up_date"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_job_applications_follow_up_date",
        table_name="job_applications",
    )
    op.drop_index(
        "ix_job_applications_application_date",
        table_name="job_applications",
    )
    op.drop_index(
        "ix_job_applications_status",
        table_name="job_applications",
    )
    op.drop_index(
        "ix_job_applications_job_id",
        table_name="job_applications",
    )
    op.drop_index(
        "ix_job_applications_candidate_id",
        table_name="job_applications",
    )
    op.drop_table("job_applications")
