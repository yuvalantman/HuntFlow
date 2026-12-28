"""Application status vocabulary (TRK-04.1)."""

from enum import StrEnum


class Status(StrEnum):
    """Exactly the six application statuses."""

    SAVED = "Saved"
    APPLIED = "Applied"
    INTERVIEWING = "Interviewing"
    OFFER = "Offer"
    REJECTED = "Rejected"
    WITHDRAWN = "Withdrawn"
