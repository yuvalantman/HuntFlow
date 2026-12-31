"""Application model (design §4)."""

from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base, UtcDateTime
from app.models.status import Status

_STATUS_LIST = ", ".join(f"'{s.value}'" for s in Status)


class Application(Base):
    """A tracked opportunity; the service alone writes `*_norm` columns."""

    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "company_norm",
            "role_norm",
            name="uq_applications_user_company_role",
        ),
        CheckConstraint(f"status IN ({_STATUS_LIST})", name="ck_applications_status"),
        CheckConstraint(
            "portal_url IS NULL OR portal_url LIKE 'http%'",
            name="ck_applications_portal_url",
        ),
        Index("ix_applications_user_status", "user_id", "status"),
        Index("ix_applications_user_deadline", "user_id", "deadline"),
        Index("ix_applications_user_reminder_date", "user_id", "reminder_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    company: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)
    company_norm: Mapped[str] = mapped_column(String, nullable=False)
    role_norm: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    notes: Mapped[str | None] = mapped_column(String, nullable=True)
    portal_url: Mapped[str | None] = mapped_column(String, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    reminder_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
    status_changed_at: Mapped[datetime] = mapped_column(UtcDateTime, nullable=False)
