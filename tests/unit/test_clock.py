"""Clock, SystemClock and FixedClock (design D-10)."""

import ast
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from app.clock import SystemClock
from tests.conftest import FixedClock

APP = Path(__file__).resolve().parents[2] / "app"


def test_system_clock_now_is_aware_utc():
    """TRK-06.7 (partial): the stalled comparison uses a timezone-aware UTC instant."""
    now = SystemClock().now_utc()
    assert now.tzinfo is not None
    assert now.utcoffset() == timedelta(0)


def test_system_clock_local_date_differs_from_utc_date(monkeypatch):
    """TRK-05.7 (partial): the local date is used, not the UTC date, near midnight."""

    class FakeDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                # Naive local wall clock: the 14th. astimezone() keeps the wall clock.
                return cls(2026, 12, 14, 0, 30)
            return datetime(2026, 12, 13, 22, 30, tzinfo=UTC).astimezone(tz)

    monkeypatch.setattr("app.clock.datetime", FakeDatetime)
    assert SystemClock().today_local() == date(2026, 12, 14)
    assert SystemClock().now_utc() == datetime(2026, 12, 13, 22, 30, tzinfo=UTC)


def test_system_clock_today_is_a_date():
    """TRK-05.7 (partial): deadlines and reminders use the system local date."""
    today = SystemClock().today_local()
    assert type(today) is date


def test_fixed_clock_returns_set_values(fixed_clock):
    """TRK-05.7 (partial): a fixed clock gives the same instant and date every call."""
    assert fixed_clock.now_utc() == datetime(2026, 12, 13, 9, 0, tzinfo=UTC)
    assert fixed_clock.today_local() == date(2026, 12, 13)
    assert fixed_clock.now_utc() == fixed_clock.now_utc()


def test_fixed_clock_advance_moves_instant_and_date(fixed_clock):
    """TRK-06.7 (partial): advancing 336 h moves the instant and local date."""
    fixed_clock.advance(timedelta(hours=336))
    assert fixed_clock.now_utc() == datetime(2026, 12, 27, 9, 0, tzinfo=UTC)
    assert fixed_clock.today_local() == date(2026, 12, 27)


def test_fixed_clock_set_today_leaves_instant(fixed_clock):
    """TRK-05.7 (partial): the local date can be set independently of the instant."""
    fixed_clock.set_today(date(2026, 12, 19))
    assert fixed_clock.today_local() == date(2026, 12, 19)
    assert fixed_clock.now_utc().date() == date(2026, 12, 13)


def test_fixed_clock_normalizes_offset_to_utc():
    """TRK-06.7 (partial): a non-UTC aware value is returned as UTC."""
    plus_one = timezone(timedelta(hours=1))
    clock = FixedClock(datetime(2026, 12, 13, 10, 0, tzinfo=plus_one))
    assert clock.now_utc() == datetime(2026, 12, 13, 9, 0, tzinfo=UTC)
    assert clock.now_utc().utcoffset() == timedelta(0)


def test_fixed_clock_rejects_naive_datetime(fixed_clock):
    """TRK-06.7 (partial): naive datetimes are rejected at construction and on set."""
    with pytest.raises(ValueError):
        FixedClock(datetime(2026, 12, 13, 9, 0))
    with pytest.raises(ValueError):
        fixed_clock.set(datetime(2026, 12, 13, 9, 0))


def test_only_clock_module_reads_system_time():
    """TRK-05.7 (partial), TRK-06.7 (partial): only clock.py reads system time."""
    offenders = []
    for path in APP.rglob("*.py"):
        if path.name == "clock.py" and path.parent == APP:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in {"now", "today", "utcnow"}
            ):
                offenders.append(f"{path.relative_to(APP)}:{node.lineno}")
    assert offenders == []
