"""Text normalization shared by duplicate checks and filters (DEC-03)."""


def normalize_text(value: str) -> str:
    """Trim, collapse whitespace runs to one space and apply Unicode case folding.

    Accents and punctuation are kept, so "A-Corp" and "ACorp" stay different.
    """
    return " ".join(value.split()).casefold()
