"""Injected time source (design D-10). The only module that reads the system time."""

from datetime import UTC, date, datetime
from typing import Protocol


class Clock(Protocol):
    """Two notions of time: a UTC instant and the system local date."""

    def now_utc(self) -> datetime:
        """Current instant as a timezone-aware UTC datetime."""
        ...

    def today_local(self) -> date:
        """Current date in the system local time zone."""
        ...


class SystemClock:
    """Production clock backed by the operating system."""

    def now_utc(self) -> datetime:
        return datetime.now(UTC)

    def today_local(self) -> date:
        return datetime.now().astimezone().date()
