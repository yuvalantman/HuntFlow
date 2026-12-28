"""TRK-07 Use an optional portal link: unit tests for app/schemas/validators.py."""

import pytest

from app.schemas.validators import validate_portal_url

PREFIX = "https://example.com/"
MAX_LENGTH = 2048  # design-overview.md section 3.3, not from the criteria


def url_of_length(length: int) -> str:
    """Return an https URL with exactly `length` characters."""
    return PREFIX + "a" * (length - len(PREFIX))


ACCEPTED = [
    "http://example.com",
    "https://example.com",
    "https://example.com/careers/apply",
    "https://example.com/careers?job=42&ref=mail#apply",
    "https://example.com:8443/portal",
    "https://jobs.example.co.uk/a/b",
]

# Each rejected value is paired with the reason it is refused.
REJECTED = [
    ("javascript:alert(1)", "other scheme"),
    ("data:text/html,hello", "other scheme"),
    ("ftp://example.com/file", "other scheme"),
    ("file:///etc/passwd", "other scheme"),
    ("mailto:jobs@example.com", "other scheme"),
    ("https://", "missing host"),
    ("https:///careers", "missing host"),
    ("http://:8080/careers", "missing host"),
    ("https://user:password@example.com/jobs", "embedded credentials"),
    ("https://user@example.com/jobs", "embedded username"),
    ("https://:password@example.com/jobs", "embedded password"),
    ("/careers/42", "relative URL"),
    ("careers/42", "relative URL"),
    ("//example.com/careers", "scheme-relative URL"),
    ("example.com/careers", "no scheme"),
    (" https://example.com", "leading space"),
    ("https://example.com\n", "trailing newline"),
    ("https://exa mple.com/jobs", "space in host"),
    ("https://exa\nmple.com/jobs", "newline in host"),
    ("https://example.com/a b", "space in path"),
    ("https://example.com/\x00", "control character"),
    ("https://\\example.com", "backslash"),
    ("", "empty"),
    ("   ", "blank"),
]


@pytest.mark.parametrize("value", ACCEPTED)
def test_accepts_absolute_http_or_https_url_and_returns_it(value):
    """TRK-07.1 (partial): a valid URL is accepted and returned (saving: T-17)."""
    assert validate_portal_url(value) == value


def test_accepts_url_at_the_length_limit():
    """TRK-07.1 (partial): 2048 characters, the design limit, is accepted."""
    value = url_of_length(MAX_LENGTH)
    assert len(value) == MAX_LENGTH
    assert validate_portal_url(value) == value


@pytest.mark.parametrize(("value", "reason"), REJECTED)
def test_rejects_unusable_portal_url(value, reason):
    """TRK-07.2 (partial): the URL is refused (nothing stored: T-17)."""
    with pytest.raises(ValueError):
        validate_portal_url(value)


@pytest.mark.parametrize(("value", "reason"), REJECTED)
def test_rejection_explains_http_or_https_is_needed(value, reason):
    """TRK-07.2 (partial): the message names the accepted input, http and https."""
    with pytest.raises(ValueError) as error:
        validate_portal_url(value)
    message = str(error.value).lower()
    assert "http" in message
    assert "https" in message


def test_rejects_url_over_the_length_limit():
    """TRK-07.2 (partial): 2049 characters, over the design limit, is refused."""
    value = url_of_length(MAX_LENGTH + 1)
    assert len(value) == MAX_LENGTH + 1
    with pytest.raises(ValueError):
        validate_portal_url(value)
