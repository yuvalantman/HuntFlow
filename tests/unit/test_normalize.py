"""TRK-03 Prevent duplicate applications: unit tests for app/services/normalize.py."""

import pytest

from app.services.normalize import normalize_text

# Expected values from DEC-03: trim, collapse whitespace, Unicode case folding,
# keep accents and punctuation.
CASES = [
    ("Acme", "acme"),
    ("  Acme  ", "acme"),
    ("ACME   Corp", "acme corp"),
    ("Acme\t\nCorp", "acme corp"),
    ("Straße", "strasse"),
    ("Café", "café"),
    ("A-Corp", "a-corp"),
]


@pytest.mark.parametrize(("value", "expected"), CASES)
def test_normalizes_company_and_role_text(value, expected):
    """TRK-03.1 (partial): DEC-03 gives the comparison key (rejection: T-16)."""
    assert normalize_text(value) == expected


@pytest.mark.parametrize(
    ("first", "second"),
    [("Acme  Corp", " acme corp "), ("STRASSE", "Straße")],
)
def test_variants_compare_equal(first, second):
    """TRK-03.1 (partial): accidental case and spacing variants share one key."""
    assert normalize_text(first) == normalize_text(second)


@pytest.mark.parametrize(
    ("first", "second"),
    [("A-Corp", "ACorp"), ("Café", "Cafe")],
)
def test_punctuation_and_accents_stay_distinct(first, second):
    """TRK-03.1 (partial): punctuation and accents are kept."""
    assert normalize_text(first) != normalize_text(second)


def test_blank_text_normalizes_to_empty_string():
    """TRK-03.1 (partial): whitespace-only text becomes empty."""
    assert normalize_text(" \t ") == ""
