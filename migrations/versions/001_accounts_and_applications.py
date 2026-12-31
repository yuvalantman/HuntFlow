"""Accounts and applications tables (design overview §4.2).

Revision ID: 001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "001"
down_revision = None
branch_labels = None
depends_on = None

STATUSES = "'Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected', 'Withdrawn'"


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email_norm", sa.String(), nullable=False),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(32), nullable=False),
        sa.UniqueConstraint("email_norm", name="uq_users_email_norm"),
    )
    op.create_table(
        "web_sessions",
        sa.Column("id_hash", sa.String(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("csrf_token", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(32), nullable=False),
        sa.Column("expires_at", sa.String(32), nullable=False),
    )
    op.create_index("ix_web_sessions_user_id", "web_sessions", ["user_id"])
    op.create_table(
        "mcp_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(), nullable=False),
        sa.Column("label", sa.String(), nullable=False),
        sa.Column("created_at", sa.String(32), nullable=False),
        sa.Column("revoked_at", sa.String(32), nullable=True),
        sa.UniqueConstraint("token_hash", name="uq_mcp_tokens_token_hash"),
    )
    op.create_index("ix_mcp_tokens_user_id", "mcp_tokens", ["user_id"])
    op.create_table(
        "user_settings",
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("stalled_days", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "stalled_days BETWEEN 1 AND 365", name="ck_user_settings_stalled_days"
        ),
    )
    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("company", sa.String(), nullable=False),
        sa.Column("role", sa.String(), nullable=False),
        sa.Column("company_norm", sa.String(), nullable=False),
        sa.Column("role_norm", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("notes", sa.String(), nullable=True),
        sa.Column("portal_url", sa.String(), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("reminder_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.String(32), nullable=False),
        sa.Column("status_changed_at", sa.String(32), nullable=False),
        sa.UniqueConstraint(
            "user_id",
            "company_norm",
            "role_norm",
            name="uq_applications_user_company_role",
        ),
        sa.CheckConstraint(f"status IN ({STATUSES})", name="ck_applications_status"),
        sa.CheckConstraint(
            "portal_url IS NULL OR portal_url LIKE 'http%'",
            name="ck_applications_portal_url",
        ),
    )
    op.create_index(
        "ix_applications_user_status", "applications", ["user_id", "status"]
    )
    op.create_index(
        "ix_applications_user_deadline", "applications", ["user_id", "deadline"]
    )
    op.create_index(
        "ix_applications_user_reminder_date",
        "applications",
        ["user_id", "reminder_date"],
    )


def downgrade() -> None:
    op.drop_table("applications")
    op.drop_table("user_settings")
    op.drop_table("mcp_tokens")
    op.drop_table("web_sessions")
    op.drop_table("users")
