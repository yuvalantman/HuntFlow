"""Account models: users, web sessions, MCP tokens, settings (design §4)."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base, UtcDateTime


class User(Base):
    """A job seeker. Owns every other record."""

    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email_norm", name="uq_users_email_norm"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email_norm: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class WebSession(Base):
    """Server-side web session; only the SHA-256 of the cookie value is stored."""

    __tablename__ = "web_sessions"

    id_hash: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    csrf_token: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)


class McpToken(Base):
    """Personal access token, stored as a hash; no `last_used_at` (§4.2)."""

    __tablename__ = "mcp_tokens"
    __table_args__ = (
        UniqueConstraint("token_hash", name="uq_mcp_tokens_token_hash"),
        Index("ix_mcp_tokens_user_id", "user_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String, nullable=False)
    label: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)


class UserSettings(Base):
    """Per-user settings. `alert_threshold` arrives with Wave 2."""

    __tablename__ = "user_settings"
    __table_args__ = (
        CheckConstraint(
            "stalled_days BETWEEN 1 AND 365", name="ck_user_settings_stalled_days"
        ),
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    stalled_days: Mapped[int] = mapped_column(Integer, nullable=False, default=14)
