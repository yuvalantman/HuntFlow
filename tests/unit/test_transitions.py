"""TRK-04 Validate application status: unit tests for app/services/transitions.py."""

import pytest

from app.models.status import Status
from app.services.errors import InvalidTransitionError
from app.services.transitions import TransitionRules

# Expected values copied from the TRK-04 table in
# .kiro/specs/application-tracker/requirements.md (DEC-02), not from the code.
COLUMNS = ["Saved", "Applied", "Interviewing", "Offer", "Rejected", "Withdrawn"]
TABLE = {
    "Saved": ["Same", "Allow", "Reject", "Reject", "Reject", "Allow"],
    "Applied": ["Reject", "Same", "Allow", "Allow", "Allow", "Allow"],
    "Interviewing": ["Reject", "Reject", "Same", "Allow", "Allow", "Allow"],
    "Offer": ["Reject", "Reject", "Reject", "Same", "Allow", "Allow"],
    "Rejected": ["Reject", "Reject", "Reject", "Reject", "Same", "Reject"],
    "Withdrawn": ["Reject", "Reject", "Reject", "Reject", "Reject", "Same"],
}
CELLS = [
    (current, requested, outcome)
    for current, row in TABLE.items()
    for requested, outcome in zip(COLUMNS, row, strict=True)
]
ALLOW = [(c, r) for c, r, o in CELLS if o == "Allow"]
SAME = [(c, r) for c, r, o in CELLS if o == "Same"]
REJECT = [(c, r) for c, r, o in CELLS if o == "Reject"]


def permits(current: str, requested: str) -> bool:
    """Return True when TransitionRules accepts the change, False when it refuses."""
    try:
        TransitionRules.check(Status(current), Status(requested))
    except InvalidTransitionError:
        return False
    return True


def test_transcribed_table_has_the_expected_cell_counts():
    """TRK-04.5 (partial): the transcribed table has 11 Allow, 19 Reject, 6 Same."""
    assert len(CELLS) == 36
    assert (len(ALLOW), len(REJECT), len(SAME)) == (11, 19, 6)


def test_status_vocabulary_is_exactly_the_six_names():
    """TRK-04.1 (partial): Status holds exactly the six names (database: T-10)."""
    assert {s.value for s in Status} == set(COLUMNS)
    assert len(list(Status)) == 6


@pytest.mark.parametrize("name", ["Accepted", "saved", "SAVED", " Saved", "Closed", ""])
def test_status_rejects_names_outside_the_vocabulary(name):
    """TRK-04.1 (partial): other names are not statuses (database: T-10)."""
    with pytest.raises(ValueError):
        Status(name)


@pytest.mark.parametrize(("current", "requested"), ALLOW)
def test_allows_permitted_transition(current, requested):
    """TRK-04.3 (partial): the matrix permits the change (persisting: T-18)."""
    assert permits(current, requested)


@pytest.mark.parametrize(("current", "requested"), SAME)
def test_same_status_is_accepted_without_error(current, requested):
    """TRK-04.4 (partial): the same status is accepted (status-change time: T-18)."""
    assert permits(current, requested)


@pytest.mark.parametrize(("current", "requested"), REJECT)
def test_rejects_prohibited_transition(current, requested):
    """TRK-04.5 (partial): the matrix refuses the change (stored status: T-18)."""
    with pytest.raises(InvalidTransitionError):
        TransitionRules.check(Status(current), Status(requested))


@pytest.mark.parametrize(("current", "requested"), REJECT)
def test_rejection_names_current_and_requested_status(current, requested):
    """TRK-04.6 (partial): the error names both statuses (wording: T-18, 409: T-24)."""
    with pytest.raises(InvalidTransitionError) as error:
        TransitionRules.check(Status(current), Status(requested))
    assert current in str(error.value)
    assert requested in str(error.value)
