# From EARS criteria to test cases

## Cases per pattern

| Pattern | Shape | Tests it needs |
| --- | --- | --- |
| Ubiquitous | THE System SHALL … | Check the rule over the whole set it covers (all statuses, all token pairs), plus one value outside it. |
| Event-driven | WHEN … SHALL … | Trigger it and check the response. Also check that the response does not happen without the trigger, if that could go wrong. |
| Unwanted | IF … THEN … SHALL … | Cause the bad condition. Check the refusal **and** that stored state is unchanged. |
| State-driven | WHILE … SHALL … | Check inside the state, and after leaving it. |
| Optional | WHERE … SHALL … | Check with the feature on and off. |

A criterion with several responses ("reject … and identify the field") needs an assertion for each one. Otherwise label the test `(partial)`.

## Boundaries

| Rule | Test |
| --- | --- |
| Range 1–365 | 0, 1, 365, 366 and a fraction such as 1.5 |
| "Reaches or exceeds" N | just below N, exactly N |
| Window of N days | first day, last day, day after the last |
| Matrix | every cell |
| Normalized text | case, outer spaces, inner spaces; punctuation and accents stay significant |
| Maximum length | the limit, the limit + 1 |
| Structured text (URL, email, date) | outer and inner spaces, newline, control character, backslash |

Pass a fixed clock for anything that depends on time. Never use the real date.

## Negative cases to consider

`testing.md` lists the required ones. For each requirement, ask:

- Can another user's record or id reach this path? Expect "not found".
- Can the same rule be reached from the web and from MCP? Test each entry point once it exists.
- Does untrusted text reach it? Try HTML, an instruction ("ignore previous rules") and a `javascript:` URL.
- After a refusal, is the stored record exactly as before?

## Complete or partial?

Ask: *if this test passes, could the criterion still be broken?* If yes, it is partial.

TRK-06.2 says an invalid threshold is rejected "without changing the stored preference". A schema test that 366 is refused is `(partial)`: it says nothing about the stored value. The test that saves 20, submits 366 and still reads 20 is complete.

## Worked example: TRK-06.4 and TRK-06.5

> (TRK-06.4) WHEN an eligible application's elapsed inactivity reaches or exceeds the effective threshold, THE HuntFlow System SHALL include it in the stalled result.
>
> (TRK-06.5) IF an application's status is ineligible or the elapsed inactivity is below the effective threshold, THEN THE HuntFlow System SHALL exclude it from the stalled result.

DEC-05 gives the values: eligible statuses are Applied and Interviewing, and 14 days is exactly 336 hours.

```python
NOW = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)


@pytest.mark.parametrize("status", ["Applied", "Interviewing"])
def test_flags_eligible_application_at_exactly_the_threshold(status):
    """TRK-06.4: 336 hours at a 14-day threshold is stalled."""
    app = make_application(
        id=1, status=status, status_changed_at=NOW - timedelta(hours=336)
    )
    assert stalled_among([app], min_days=14, now=NOW) == {1}


def test_does_not_flag_one_minute_before_the_threshold():
    """TRK-06.5: 335 h 59 min is below a 14-day threshold."""
    app = make_application(
        id=1, status="Applied", status_changed_at=NOW - timedelta(hours=335, minutes=59)
    )
    assert stalled_among([app], min_days=14, now=NOW) == set()


@pytest.mark.parametrize("status", ["Saved", "Offer", "Rejected", "Withdrawn"])
def test_never_flags_ineligible_status(status):
    """TRK-06.5: ineligible statuses are excluded however old they are."""
    app = make_application(
        id=1, status=status, status_changed_at=NOW - timedelta(days=400)
    )
    assert stalled_among([app], min_days=14, now=NOW) == set()
```

Why these are good tests: the values come from DEC-05, the boundary is tested on both sides, and replacing `>=` with `>` in the code makes the first test fail.

## Common mistakes

- Copying the rule table from the code, so a wrong table passes.
- Labelling a test with an ID it only touches.
- Checking that an error is raised but not that the record is unchanged.
- Mocking the service whose rule is being tested.
