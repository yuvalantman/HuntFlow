"""Database base tests. All use a temporary database file, never `huntflow.db`."""

import sqlite3
from datetime import UTC, datetime, timedelta, timezone
from typing import Annotated

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import ForeignKey, Integer, select, text
from sqlalchemy.exc import StatementError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.config import Settings
from app.db import UtcDateTime, make_engine, make_session_factory, transaction
from app.main import create_app, get_db


class _TestBase(DeclarativeBase):
    pass


class _Parent(_TestBase):
    __tablename__ = "parent"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)


class _Child(_TestBase):
    __tablename__ = "child"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    parent_id: Mapped[int] = mapped_column(ForeignKey("parent.id"))
    at: Mapped[datetime | None] = mapped_column(UtcDateTime, nullable=True)


@pytest.fixture
def engine(tmp_path):
    eng = make_engine(tmp_path / "test.db")
    _TestBase.metadata.create_all(eng)
    yield eng
    eng.dispose()


def test_naive_datetime_rejected(engine):
    """TRK-NFR-01.1 (partial):

    UtcDateTime rejects naive values and round-trips aware ones.
    """
    factory = make_session_factory(engine)
    with factory() as db:
        db.add(_Parent(id=1))
        db.flush()
        db.add(_Child(id=1, parent_id=1, at=datetime(2026, 12, 1, 9, 0)))
        with pytest.raises(StatementError, match="naive datetime rejected"):
            db.commit()
    aware = datetime(2026, 12, 1, 9, 0, tzinfo=timezone(timedelta(hours=2)))
    with factory() as db, transaction(db):
        db.add(_Parent(id=1))
        db.flush()
        db.add(_Child(id=1, parent_id=1, at=aware))
    with factory() as db:
        got = db.scalar(select(_Child.at))
    assert got == aware
    assert got.utcoffset() == timedelta(0)
    assert got.tzinfo is UTC


def test_exception_in_transaction_commits_nothing(engine):
    """TRK-NFR-01.3 (partial), ACC-03.6 (partial):

    A failure inside the helper leaves the prior state.
    """
    factory = make_session_factory(engine)
    with factory() as db, transaction(db):
        db.add(_Parent(id=1))
    with factory() as db:
        with pytest.raises(RuntimeError):
            with transaction(db):
                db.add(_Parent(id=2))
                db.flush()
                raise RuntimeError("boom")
    with factory() as db:
        assert db.scalars(select(_Parent.id)).all() == [1]


def test_foreign_keys_on_for_every_connection(engine):
    """TRK-NFR-01.3 (partial):

    Every pooled connection has foreign keys on and WAL mode.
    """
    c1, c2 = engine.connect(), engine.connect()
    try:
        for conn in (c1, c2):
            assert conn.execute(text("PRAGMA foreign_keys")).scalar() == 1
            assert conn.execute(text("PRAGMA journal_mode")).scalar() == "wal"
    finally:
        c1.close()
        c2.close()
    with Session(engine) as db:
        db.add(_Child(id=1, parent_id=99))
        with pytest.raises(Exception, match="FOREIGN KEY"):
            db.commit()


def test_lifespan_migrates_and_serves_get_db(tmp_path):
    """TRK-NFR-01.1 (partial): startup on an empty folder creates the database."""
    db_file = tmp_path / "fresh.db"
    app = create_app(Settings(db_path=db_file))

    @app.get("/_ping")
    def ping(db: Annotated[Session, Depends(get_db)]) -> dict:
        return {"one": db.execute(text("SELECT 1")).scalar()}

    with TestClient(app) as client:
        assert client.get("/_ping").json() == {"one": 1}
    assert db_file.exists()


def test_rollback_clears_flushed_row_in_same_session(engine):
    """TRK-NFR-01.3 (partial), ACC-03.6 (partial):

    After a failure the same session no longer sees the flushed row.
    """
    factory = make_session_factory(engine)
    with factory() as db:
        with pytest.raises(RuntimeError):
            with transaction(db):
                db.add(_Parent(id=5))
                db.flush()
                assert db.scalars(select(_Parent.id)).all() == [5]
                raise RuntimeError("boom")
        assert db.scalars(select(_Parent.id)).all() == []


def test_datetime_stored_as_utc_text(engine):
    """TRK-NFR-01.1 (partial): an aware value is stored as UTC ISO-8601 text."""
    factory = make_session_factory(engine)
    local = datetime(2026, 12, 1, 9, 0, tzinfo=timezone(timedelta(hours=2)))
    with factory() as db, transaction(db):
        db.add(_Parent(id=1))
        db.flush()
        db.add(_Child(id=1, parent_id=1, at=local))
    with engine.connect() as conn:
        raw = conn.execute(text("SELECT at FROM child WHERE id = 1")).scalar()
    assert raw == "2026-12-01T07:00:00.000000+00:00"


def test_startup_creates_alembic_version_table(tmp_path):
    """TRK-NFR-01.1 (partial):

    Startup on an empty folder migrates the app's own database.
    """
    db_file = tmp_path / "data" / "app.db"
    db_file.parent.mkdir()
    with TestClient(create_app(Settings(db_path=db_file))):
        pass
    con = sqlite3.connect(db_file)
    try:
        names = {
            r[0]
            for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
    finally:
        con.close()
    assert "alembic_version" in names
