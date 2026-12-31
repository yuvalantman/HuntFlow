"""Database base: engine, `UtcDateTime`, declarative base, transaction helper."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import Engine, String, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.types import TypeDecorator


class Base(DeclarativeBase):
    """Declarative base for every model."""


class UtcDateTime(TypeDecorator[datetime]):
    """Timezone-aware datetime stored as UTC ISO-8601 text (design §3.2).

    Naive values are rejected, because SQLite has no time zone support.
    """

    impl = String(32)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> str | None:
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("naive datetime rejected: use a timezone-aware value")
        return value.astimezone(UTC).isoformat(timespec="microseconds")

    def process_result_value(self, value: str | None, dialect) -> datetime | None:
        if value is None:
            return None
        return datetime.fromisoformat(value).astimezone(UTC)


def make_engine(db_path: Path | str) -> Engine:
    """Create an engine whose every connection has foreign keys on and WAL mode."""
    engine = create_engine(f"sqlite:///{db_path}")

    @event.listens_for(engine, "connect")
    def _configure(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")
        finally:
            cursor.close()

    return engine


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Session factory; sessions never expire objects on commit."""
    return sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def transaction(db: Session) -> Iterator[Session]:
    """Commit when the block ends normally; roll back everything on any exception."""
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
