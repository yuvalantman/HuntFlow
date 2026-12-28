"""Domain exceptions shared by services, routers and MCP tools."""

from app.models.status import Status


class DomainError(Exception):
    """Base class for all domain errors."""


class ValidationError(DomainError):
    """An input value is invalid."""

    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.field = field
        self.message = message


class DuplicateApplicationError(DomainError):
    """The user already tracks this company and role."""


class InvalidTransitionError(DomainError):
    """The requested status change is not permitted."""

    def __init__(self, current: Status, requested: Status) -> None:
        self.current = current
        self.requested = requested
        super().__init__(
            f"Cannot change status from {current.value} to {requested.value}: "
            "this transition is unavailable."
        )


class NotFoundError(DomainError):
    """The record does not exist or belongs to another user."""


class AuthenticationError(DomainError):
    """Credentials or token are missing or invalid."""
