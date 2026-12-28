"""Shared input validators (design overview section 3.3).

Each function returns the cleaned value or raises ``ValueError`` with a message
that names the accepted input. The ``Annotated`` aliases at the bottom plug them
into Pydantic models, so web forms and MCP tools use the same rules.
"""

import re
from datetime import date
from typing import Annotated
from urllib.parse import urlsplit

from email_validator import EmailNotValidError, validate_email
from pydantic import AfterValidator, BeforeValidator, Field

DATE_FORMAT_HINT = "YYYY-MM-DD"
PORTAL_URL_MAX_LENGTH = 2048
NOTES_MAX_LENGTH = 5000
EMAIL_MAX_LENGTH = 254
PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128
LIMIT_RANGE = (1, 100)
DAYS_RANGE = (1, 365)
DEFAULT_DAYS = 7

_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_URL_FORBIDDEN = re.compile(r"[\s\x00-\x1f\x7f\\]")
_EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def validate_date(value: str) -> date:
    """Parse a 10-character ``YYYY-MM-DD`` string into a real calendar date."""
    message = f"Enter a real date in the format {DATE_FORMAT_HINT}."
    if not isinstance(value, str) or not _DATE_PATTERN.fullmatch(value):
        raise ValueError(message)
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(message) from None


def validate_portal_url(value: str) -> str:
    """Accept an absolute http or https URL with a host and no credentials."""
    message = (
        "Enter a full web address starting with http:// or https:// "
        f"(up to {PORTAL_URL_MAX_LENGTH} characters, without a username or password)."
    )
    if (
        not isinstance(value, str)
        or not value
        or len(value) > PORTAL_URL_MAX_LENGTH
        # urlsplit silently drops some of these, so refuse them before parsing.
        or _URL_FORBIDDEN.search(value)
    ):
        raise ValueError(message)
    try:
        parts = urlsplit(value)
        hostname = parts.hostname
        parts.port  # noqa: B018 - raises ValueError for a malformed port
    except ValueError:
        raise ValueError(message) from None
    if parts.scheme.lower() not in {"http", "https"} or not hostname:
        raise ValueError(message)
    if parts.username is not None or parts.password is not None or "@" in parts.netloc:
        raise ValueError(message)
    return value


def validate_notes(value: str) -> str:
    """Notes are plain text of at most 5000 characters."""
    if len(value) > NOTES_MAX_LENGTH:
        raise ValueError(f"Notes can be at most {NOTES_MAX_LENGTH} characters.")
    return value


def validate_email_address(value: str) -> str:
    """Return the trimmed, lower-cased email address if its syntax is valid (DEC-01)."""
    message = "Enter a valid email address, such as name@example.com."
    if not isinstance(value, str):
        raise ValueError(message)
    email = value.strip().lower()
    if len(email) > EMAIL_MAX_LENGTH or not _EMAIL_PATTERN.fullmatch(email):
        raise ValueError(message)
    try:
        validate_email(email, check_deliverability=False)
    except EmailNotValidError:
        raise ValueError(message) from None
    return email


def validate_password(value: str) -> str:
    """Accept 12-128 characters, untrimmed, with no composition rules."""
    if not isinstance(value, str) or not (
        PASSWORD_MIN_LENGTH <= len(value) <= PASSWORD_MAX_LENGTH
    ):
        raise ValueError(
            f"Password must be {PASSWORD_MIN_LENGTH} to "
            f"{PASSWORD_MAX_LENGTH} characters."
        )
    return value


def _parse_if_text(value: object) -> object:
    return validate_date(value) if isinstance(value, str) else value


# Pydantic field types. ``limit`` has no default on purpose (DEC-06).
Email = Annotated[str, AfterValidator(validate_email_address)]
Password = Annotated[str, AfterValidator(validate_password)]
PortalUrl = Annotated[str, AfterValidator(validate_portal_url)]
Notes = Annotated[str, AfterValidator(validate_notes)]
IsoDate = Annotated[date, BeforeValidator(_parse_if_text)]
Limit = Annotated[int, Field(ge=LIMIT_RANGE[0], le=LIMIT_RANGE[1])]
Days = Annotated[int, Field(ge=DAYS_RANGE[0], le=DAYS_RANGE[1])]
MinDays = Days
