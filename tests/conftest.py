"""Shared test fixtures."""

from datetime import UTC, date, datetime, timedelta

import pytest


class FixedClock:
    """Test clock whose instant and local date are set and advanced by the test."""

    def __init__(self, now: datetime, today: date | None = None) -> None:
        self._now = self._check(now)
        self._today = today if today is not None else self._now.date()

    @staticmethod
    def _check(value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("FixedClock needs a timezone-aware datetime")
        return value.astimezone(UTC)

    def now_utc(self) -> datetime:
        return self._now

    def today_local(self) -> date:
        return self._today

    def set(self, now: datetime, today: date | None = None) -> None:
        """Set the instant; the local date follows it unless given."""
        self._now = self._check(now)
        self._today = today if today is not None else self._now.date()

    def set_today(self, today: date) -> None:
        """Set only the local date."""
        self._today = today

    def advance(self, delta: timedelta) -> None:
        """Move the instant forward; the local date moves by whole days crossed."""
        before = self._now
        self._now = before + delta
        self._today += self._now.date() - before.date()


@pytest.fixture
def fixed_clock() -> FixedClock:
    """A FixedClock at 2026-12-13 09:00 UTC."""
    return FixedClock(datetime(2026, 12, 13, 9, 0, tzinfo=UTC))
