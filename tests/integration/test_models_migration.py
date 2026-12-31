"""Models and migration 001, on a database built by the migration."""

import sqlite3
from datetime import UTC, datetime, timedelta, timezone

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import inspect

import app.models  # noqa: F401
from app.db import Base, make_engine, make_session_factory
from app.migrate import upgrade_head
from app.models import Application, User, UserSettings

USER_SQL = (
    "INSERT INTO users (id, email_norm, password_hash, created_at)"
    " VALUES (?, ?, 'h', ?)"
)
NOW = datetime(2026, 12, 13, 9, 0, tzinfo=UTC).isoformat()

DESIGNED_COLUMNS = {
    "users": {"id", "email_norm", "password_hash", "created_at"},
    "web_sessions": {"id_hash", "user_id", "csrf_token", "created_at", "expires_at"},
    "mcp_tokens": {"id", "user_id", "token_hash", "label", "created_at", "revoked_at"},
    "user_settings": {"user_id", "stalled_days"},
    "applications": {
        "id",
        "user_id",
        "company",
        "role",
        "company_norm",
        "role_norm",
        "status",
        "notes",
        "portal_url",
        "deadline",
        "reminder_date",
        "created_at",
        "status_changed_at",
    },
}


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "migrated.db"
    upgrade_head(path)
    return path


@pytest.fixture
def conn(db_path):
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys=ON")
    connection.execute(USER_SQL, (1, "a@x.io", NOW))
    yield connection
    connection.close()


def _app(conn, **over):
    row = {
        "user_id": 1,
        "company": "Acme",
        "role": "Dev",
        "company_norm": "acme",
        "role_norm": "dev",
        "status": "Saved",
        "portal_url": None,
        "created_at": NOW,
        "status_changed_at": NOW,
    }
    row.update(over)
    cols = ", ".join(row)
    marks = ", ".join("?" for _ in row)
    conn.execute(
        f"INSERT INTO applications ({cols}) VALUES ({marks})", list(row.values())
    )


def test_each_table_holds_only_designed_columns(db_path):
    """ACC-NFR-02.1, MCP-NFR-01.1 (partial): only designed columns; no last_used_at."""
    engine = make_engine(db_path)
    insp = inspect(engine)
    tables = set(insp.get_table_names()) - {"alembic_version"}
    assert tables == set(DESIGNED_COLUMNS)
    for table, expected in DESIGNED_COLUMNS.items():
        assert {c["name"] for c in insp.get_columns(table)} == expected
    engine.dispose()


def test_alembic_finds_no_difference_between_models_and_migration(db_path):
    """ACC-NFR-02.1: models and migration 001 describe the same schema."""
    engine = make_engine(db_path)
    with engine.connect() as connection:
        ctx = MigrationContext.configure(connection, opts={"compare_type": True})
        assert compare_metadata(ctx, Base.metadata) == []
    engine.dispose()


def test_duplicate_normalized_application_rejected(conn):
    """TRK-03.5 (partial): the database allows one record per owner and pair."""
    _app(conn)
    with pytest.raises(sqlite3.IntegrityError):
        _app(conn, company="ACME ")
    conn.execute(USER_SQL, (2, "b@x.io", NOW))
    _app(conn, user_id=2)  # another owner may track the same pair


def test_status_outside_the_six_rejected(conn):
    """TRK-04.1: only the six statuses are accepted."""
    for status in (
        "Saved",
        "Applied",
        "Interviewing",
        "Offer",
        "Rejected",
        "Withdrawn",
    ):
        _app(conn, status=status, company_norm=status, role_norm=status)
    with pytest.raises(sqlite3.IntegrityError):
        _app(conn, status="applied", company_norm="x", role_norm="x")


def test_non_http_portal_url_rejected(conn):
    """TRK-07.2 (partial): the database rejects a portal URL not starting with http."""
    _app(conn, portal_url="https://jobs.example.com/a")
    with pytest.raises(sqlite3.IntegrityError):
        _app(conn, portal_url="javascript:alert(1)", company_norm="y", role_norm="y")


def test_duplicate_email_rejected(conn):
    """ACC-01.3 (partial): the database allows one user per normalized email."""
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(USER_SQL, (3, "a@x.io", NOW))


def test_duplicate_token_hash_rejected(conn):
    """MCP-NFR-01.1 (partial): token hashes are unique in the database."""
    sql = (
        "INSERT INTO mcp_tokens (user_id, token_hash, label, created_at)"
        " VALUES (1, 'h1', 'l', ?)"
    )
    conn.execute(sql, (NOW,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, (NOW,))


@pytest.mark.parametrize("days", [0, 366])
def test_stalled_days_out_of_range_rejected(conn, days):
    """TRK-06.2 (partial): the database rejects stalled_days outside 1 to 365."""
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO user_settings (user_id, stalled_days) VALUES (1, ?)", (days,)
        )


def test_orphan_rows_rejected_and_deleting_user_cascades(conn):
    """ACC-03.3 (partial), ACC-NFR-01.2 (partial): child rows need an owner.

    Child rows also go with the owner. Only the database cascade is checked.

    Only the database cascade is checked, not the deletion operation or session hashing.
    """
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO web_sessions"
            " (id_hash, user_id, csrf_token, created_at, expires_at)"
            " VALUES ('s', 99, 't', ?, ?)",
            (NOW, NOW),
        )
    conn.execute(
        "INSERT INTO web_sessions"
        " (id_hash, user_id, csrf_token, created_at, expires_at)"
        " VALUES ('s', 1, 't', ?, ?)",
        (NOW, NOW),
    )
    conn.execute("INSERT INTO user_settings (user_id, stalled_days) VALUES (1, 14)")
    _app(conn)
    conn.execute("DELETE FROM users WHERE id = 1")
    for table in ("web_sessions", "user_settings", "applications"):
        assert conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0


def test_required_indexes_exist(db_path):
    """DSH-NFR-02.1 (partial): the designed indexes exist with the designed columns."""
    engine = make_engine(db_path)
    insp = inspect(engine)
    expected = {
        "applications": {
            "ix_applications_user_status": ["user_id", "status"],
            "ix_applications_user_deadline": ["user_id", "deadline"],
            "ix_applications_user_reminder_date": ["user_id", "reminder_date"],
        },
        "mcp_tokens": {"ix_mcp_tokens_user_id": ["user_id"]},
    }
    for table, indexes in expected.items():
        found = {i["name"]: i["column_names"] for i in insp.get_indexes(table)}
        for name, columns in indexes.items():
            assert found.get(name) == columns
    engine.dispose()


def test_same_user_may_reuse_company_or_role_alone(conn):
    """TRK-03.1 (partial): only the company and role pair together is unique."""
    _app(conn)
    _app(conn, role="Tester", role_norm="tester")  # same company, other role
    _app(conn, company="Globex", company_norm="globex")  # same role, other company
    assert conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0] == 3


@pytest.mark.parametrize("days", [1, 365])
def test_stalled_days_boundaries_accepted(conn, days):
    """TRK-06.2 (partial): stalled_days 1 and 365 are accepted by the database."""
    conn.execute(
        "INSERT INTO user_settings (user_id, stalled_days) VALUES (1, ?)", (days,)
    )
    row = conn.execute("SELECT stalled_days FROM user_settings").fetchone()
    assert row[0] == days


def test_only_designed_columns_are_nullable(db_path):
    """ACC-NFR-02.1 (partial): only the optional columns can be NULL."""
    expected = {
        ("mcp_tokens", "revoked_at"),
        ("applications", "notes"),
        ("applications", "portal_url"),
        ("applications", "deadline"),
        ("applications", "reminder_date"),
    }
    engine = make_engine(db_path)
    insp = inspect(engine)
    nullable = set()
    for table in DESIGNED_COLUMNS:
        pk = set(insp.get_pk_constraint(table)["constrained_columns"])
        for column in insp.get_columns(table):
            if column["nullable"] and column["name"] not in pk:
                nullable.add((table, column["name"]))
    assert nullable == expected
    engine.dispose()


def test_every_child_table_cascades_from_users(db_path):
    """ACC-03.3 (partial): each child table has one user_id foreign key, cascading."""
    engine = make_engine(db_path)
    insp = inspect(engine)
    for table in DESIGNED_COLUMNS:
        fks = insp.get_foreign_keys(table)
        if table == "users":
            assert fks == []
            continue
        assert len(fks) == 1
        fk = fks[0]
        assert fk["constrained_columns"] == ["user_id"]
        assert fk["referred_table"] == "users"
        assert fk["referred_columns"] == ["id"]
        assert (fk["options"].get("ondelete") or "").upper() == "CASCADE"
    engine.dispose()


def test_saved_data_is_recovered_with_default_and_utc_times(db_path):
    """TRK-NFR-01.1 (partial): saved rows read back with default and UTC times."""
    local = timezone(timedelta(hours=2))
    written = datetime(2026, 12, 13, 11, 0, tzinfo=local)
    engine = make_engine(db_path)
    factory = make_session_factory(engine)
    with factory() as db:
        db.add(User(id=1, email_norm="a@x.io", password_hash="h", created_at=written))
        db.flush()
        db.add(UserSettings(user_id=1))
        db.add(
            Application(
                user_id=1,
                company="Acme",
                role="Dev",
                company_norm="acme",
                role_norm="dev",
                status="Saved",
                created_at=written,
                status_changed_at=written,
            )
        )
        db.commit()
    with factory() as db:
        user = db.get(User, 1)
        settings = db.get(UserSettings, 1)
        application = db.query(Application).one()
        assert settings.stalled_days == 14
        for value in (user.created_at, application.created_at):
            assert value == written
            assert value.utcoffset() == timedelta(0)
        assert application.status_changed_at == written
        assert application.status_changed_at.utcoffset() == timedelta(0)
    engine.dispose()
