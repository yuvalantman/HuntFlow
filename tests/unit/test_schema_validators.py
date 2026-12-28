"""TRK-05.6, TRK-01.3, ACC-01.2 and DEC-06: unit tests for app/schemas/validators.py."""

from datetime import date

import pytest
from pydantic import BaseModel, ValidationError

from app.schemas.validators import (
    Days,
    Email,
    IsoDate,
    Limit,
    MinDays,
    Notes,
    Password,
    validate_date,
    validate_email_address,
    validate_notes,
    validate_password,
)


class ListArgs(BaseModel):
    limit: Limit
    days: Days = 7
    min_days: MinDays | None = None


class Account(BaseModel):
    email: Email
    password: Password


class NotesHolder(BaseModel):
    notes: Notes


class DateHolder(BaseModel):
    deadline: IsoDate


@pytest.mark.parametrize(
    ("value", "expected"),
    [("2026-12-31", date(2026, 12, 31)), ("2024-02-29", date(2024, 2, 29))],
)
def test_accepts_iso_date(value, expected):
    """TRK-05.6 (partial): a real YYYY-MM-DD date is accepted (saving: T-17)."""
    assert validate_date(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "2026-02-30",
        "2025-02-29",
        "2026-13-01",
        "31/12/2026",
        "2026-1-5",
        "20261231",
        "2026-12-31T00:00",
        " 2026-12-31",
        "2026-12-31 ",
        "",
        "tomorrow",
    ],
)
def test_rejects_bad_date_and_names_format(value):
    """TRK-05.6 (partial): the message names YYYY-MM-DD (nothing stored: T-17)."""
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        validate_date(value)


def test_date_field_type_parses_text_and_rejects_compact_form():
    """TRK-05.6 (partial): the shared field type applies the same strict format."""
    assert DateHolder(deadline="2026-12-31").deadline == date(2026, 12, 31)
    with pytest.raises(ValidationError, match="YYYY-MM-DD"):
        DateHolder(deadline="20261231")


@pytest.mark.parametrize("limit", [1, 50, 100])
def test_limit_accepts_range(limit):
    """MCP-03.4 (partial): DEC-06 limit 1 to 100 is accepted."""
    assert ListArgs(limit=limit).limit == limit


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_limit_rejects_out_of_range(limit):
    """MCP-03.4 (partial): DEC-06 limit outside 1 to 100 is refused."""
    with pytest.raises(ValidationError):
        ListArgs(limit=limit)


def test_limit_is_required():
    """MCP-03.4 (partial): DEC-06 gives limit no implicit default."""
    with pytest.raises(ValidationError):
        ListArgs()


def test_days_defaults_to_seven():
    """MCP-05.1 (partial): DEC-06 days defaults to 7."""
    assert ListArgs(limit=1).days == 7


@pytest.mark.parametrize("days", [1, 365])
def test_days_and_min_days_accept_bounds(days):
    """MCP-05.4 (partial), MCP-04.4 (partial): days and min_days accept 1 and 365."""
    args = ListArgs(limit=1, days=days, min_days=days)
    assert (args.days, args.min_days) == (days, days)


@pytest.mark.parametrize("days", [0, 366])
def test_days_and_min_days_reject_outside_bounds(days):
    """MCP-05.4 (partial), MCP-04.4 (partial): outside 1 to 365 is refused."""
    with pytest.raises(ValidationError):
        ListArgs(limit=1, days=days)
    with pytest.raises(ValidationError):
        ListArgs(limit=1, min_days=days)


def test_notes_accept_5000_and_reject_5001():
    """TRK-01.3 (partial): 5000 characters pass, 5001 fail naming the limit."""
    assert validate_notes("n" * 5000) == "n" * 5000
    with pytest.raises(ValueError, match="5000"):
        validate_notes("n" * 5001)
    with pytest.raises(ValidationError):
        NotesHolder(notes="n" * 5001)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("  Ada@Example.COM  ", "ada@example.com"),
        ("first.last+tag@sub.example.org", "first.last+tag@sub.example.org"),
        ("A.B@gmail.com", "a.b@gmail.com"),
    ],
)
def test_email_is_trimmed_lowercased_and_aliases_kept(value, expected):
    """ACC-01.2 (partial): DEC-01 trims, lower-cases, keeps aliases and dots."""
    assert validate_email_address(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "plain",
        "a@b",
        "@example.com",
        "a@@example.com",
        "a b@example.com",
        "a@example..com",
        "a@-example.com",
        "a" * 250 + "@example.com",
    ],
)
def test_email_rejects_invalid_syntax(value):
    """ACC-01.2 (partial): an invalid email is refused with a correction."""
    with pytest.raises(ValueError, match="valid email"):
        validate_email_address(value)


@pytest.mark.parametrize("length", [12, 128])
def test_password_accepts_length_bounds(length):
    """ACC-01.2 (partial): DEC-01 accepts 12 and 128 characters."""
    assert validate_password("p" * length) == "p" * length


@pytest.mark.parametrize("length", [0, 11, 129])
def test_password_rejects_outside_length_bounds(length):
    """ACC-01.2 (partial): DEC-01 refuses fewer than 12 or more than 128 characters."""
    with pytest.raises(ValueError, match="12 to 128"):
        validate_password("p" * length)


def test_password_is_not_trimmed():
    """ACC-01.2 (partial): DEC-01 keeps surrounding spaces."""
    value = " " + "p" * 10 + " "
    assert validate_password(value) == value


def test_account_model_applies_both_rules():
    """ACC-01.2 (partial): shared field types clean email and check password."""
    account = Account(email=" Ada@Example.com ", password="correct horse")
    assert account.email == "ada@example.com"
    with pytest.raises(ValidationError) as error:
        Account(email="nope", password="short")
    assert {e["loc"][0] for e in error.value.errors()} == {"email", "password"}
