"""Status transition rules (TRK-04, DEC-02). The only encoding of the matrix."""

from typing import ClassVar

from app.models.status import Status
from app.services.errors import InvalidTransitionError


class TransitionRules:
    """Which status changes are permitted."""

    ALLOWED: ClassVar[dict[Status, frozenset[Status]]] = {
        Status.SAVED: frozenset({Status.APPLIED, Status.WITHDRAWN}),
        Status.APPLIED: frozenset(
            {Status.INTERVIEWING, Status.OFFER, Status.REJECTED, Status.WITHDRAWN}
        ),
        Status.INTERVIEWING: frozenset(
            {Status.OFFER, Status.REJECTED, Status.WITHDRAWN}
        ),
        Status.OFFER: frozenset({Status.REJECTED, Status.WITHDRAWN}),
        Status.REJECTED: frozenset(),
        Status.WITHDRAWN: frozenset(),
    }

    @classmethod
    def check(cls, current: Status, requested: Status) -> None:
        """Return if the change is permitted or a no-op; raise otherwise."""
        if requested == current:
            return
        if requested not in cls.ALLOWED[current]:
            raise InvalidTransitionError(current, requested)
