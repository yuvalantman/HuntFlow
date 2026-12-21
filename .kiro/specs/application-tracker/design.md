# Design Document — Application Tracker

Cross-cutting architecture, data model, time and normalization rules: [design-overview](../../../docs/design/design-overview.md) §3–§5. Kiro loads the overview with this spec through the `design-context` steering file. This file covers the tracker feature.

## Overview

`ApplicationService` is the only writer of `applications`. The web router and the MCP tools call it; neither contains rules. `DateViews` and `StalledService` are read-side services built on the same `Clock`.

## Components and interfaces

```python
# app/schemas/applications.py
class ApplicationCreate(BaseModel):
    company: str            # non-empty after normalize_text
    role: str               # non-empty after normalize_text
    status: Literal["Saved", "Applied"] = "Saved"
    portal_url: HttpUrlStr | None = None     # TRK-07 validator
    deadline: IsoDate | None = None          # TRK-05 validator
    reminder_date: IsoDate | None = None
    notes: str | None = None                 # plain text, max 5000 chars (design limit, overview §3.3)

class ApplicationUpdate(BaseModel):          # all optional; status NOT included
    company: str | None; role: str | None; notes: str | None
    portal_url: HttpUrlStr | None; deadline: IsoDate | None; reminder_date: IsoDate | None

# app/services/applications.py (all take db, user_id first)
create(db, user_id, data: ApplicationCreate) -> Application
update(db, user_id, app_id, data: ApplicationUpdate) -> Application
change_status(db, user_id, app_id, new_status) -> Application
delete(db, user_id, app_id) -> None
get(db, user_id, app_id) -> Application
list_applications(db, user_id, status=None, company=None, limit=...) -> list[Application]

# app/services/dates.py
classify(apps, today, days) -> DueSplit                 # pure: DueSplit(overdue, upcoming)
upcoming(db, user_id, days=7, clock) -> list[DueItem]   # [today, today+days-1]; loads, then classify
overdue(db, user_id, clock) -> list[DueItem]            # strictly before today; loads, then classify
clear_reminder(db, user_id, app_id) -> None

# app/services/stalled.py
stalled_among(apps, min_days, now) -> set[int]          # pure: ids of stalled applications
list_stalled(db, user_id, min_days=None, clock) -> list[StalledItem]  # loads, then stalled_among
set_threshold(db, user_id, days: int) -> None           # 1..365
```

The pure functions hold the date and stalled rules once. The dashboard calls them on rows it has already loaded (D-13), and the MCP tools reach them through `upcoming` and `list_stalled`, so both entry points classify identically (TRK-05.7, TRK-06.7).

`DueItem(application_id, company, role, kind: "deadline"|"reminder", date)`; `StalledItem(application_id, company, role, status, status_changed_at)`.

## Rules in the service layer

| Rule | Implementation |
| --- | --- |
| Normalization (TRK-03, DEC-03) | `normalize_text` writes `company_norm`, `role_norm` on create and on any edit of company or role |
| Duplicate (TRK-03.1–03.5) | pre-check for the message; `UNIQUE(user_id, company_norm, role_norm)` is the authority; `IntegrityError` → `DuplicateApplicationError`; an edit that leaves the normalized pair unchanged is excluded from the check by id (TRK-03.3) |
| Status (TRK-04) | `TransitionRules.check(current, requested)`; same status → return without writing; `status_changed_at` set only on real change |
| Initial status | `ApplicationCreate.status` accepts only Saved/Applied; the web form preselects Saved (TRK-04.2) |
| Dates (TRK-05) | validators reject non-`YYYY-MM-DD` and impossible days; updating one date never touches the other (partial update sets only supplied fields; explicit `null` clears) |
| Stalled (TRK-06, DEC-05) | eligible statuses Applied and Interviewing; stalled when `clock.now_utc() - status_changed_at >= min_days * 24h`; `min_days` default from `user_settings.stalled_days`; the per-call override does not persist |
| Portal URL (TRK-07) | validator in schema; template shows `urlsplit(url).hostname`, `target="_blank" rel="noopener noreferrer"` |
| Atomicity (TRK-01.6, TRK-02.2) | whole call inside one transaction; validation precedes any write |
| Deletion (TRK-02.5) | one `DELETE`; reminder is a column; pending suggestions cascade |

## Web interface

| Route | Behaviour |
| --- | --- |
| `GET /applications/new`, `POST /applications` | form; 409 with field message on duplicate |
| `GET /applications/{id}` | detail; 404 for absent or foreign |
| `GET /applications/{id}/edit`, `POST /applications/{id}` | edit; whole-record rollback on error |
| `POST /applications/{id}/status` | transition; 409 names current and requested status |
| `POST /applications/{id}/delete` | after a confirmation page that says what is lost (TRK-02.3) |
| `POST /applications/{id}/reminder/complete` | clears the active reminder |
| `POST /settings/stalled` | saves threshold, 422 outside 1–365 or fractional |

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| TRK-01 | `create`, `get`, `list_applications`, schema validators |
| TRK-02 | `update`, `delete`, confirmation page, transaction |
| TRK-03 | `normalize_text`, unique constraint, `IntegrityError` handling |
| TRK-04 | `TransitionRules`, `change_status` |
| TRK-05 | `DateViews` (`classify`, `upcoming`, `overdue`), date validators, `clear_reminder` |
| TRK-06 | `StalledService` (`stalled_among`, `list_stalled`), `user_settings` |
| TRK-07 | URL validator, template link attributes |
| TRK-NFR-01 | SQLite persistence, transaction per call, no outbound calls |
| TRK-NFR-02 | Jinja2 autoescape, CSP, no credential fields in the schema |

## Data models

Table `applications` and `user_settings` (overview §4): normalized columns are written only by the service, the reminder is the nullable `reminder_date` column (D-06), and `status_changed_at` is the inactivity clock.

## Error handling

| Situation | Exception | Web | MCP |
| --- | --- | --- | --- |
| Invalid field (format, length, URL, date) | `ValidationError(field, message)` | 422, message beside the field | tool error naming the argument |
| Duplicate normalized pair, including a concurrent insert caught as `IntegrityError` | `DuplicateApplicationError` | 409, "You already track {role} at {company}." | duplicate tool error |
| Prohibited transition | `InvalidTransitionError(current, requested)` | 409 naming both statuses (TRK-04.6) | not reachable |
| Absent or foreign id | `NotFoundError` | 404, identical for both | "not found" |

Every call runs in one transaction, so any of these leaves the record exactly as it was (TRK-01.6, TRK-02.2).

## Correctness properties

1. For every (current, requested) pair, `TransitionRules.check` agrees with the TRK-04 matrix.
2. No two rows share `(user_id, company_norm, role_norm)`, whatever the order or concurrency of writes.
3. `status_changed_at` changes only when the stored status changes.

## Testing strategy

Unit: all 36 transition cells; normalization examples from DEC-03; stalled at 335 h 59 m and 336 h with a fixed clock; window edges (Dec 19 in, Dec 20 out for a 7-day window starting Dec 13). Integration: two threads creating the same pair yield one row; `javascript:` and `user:pw@host` URLs rejected; `<script>` in notes rendered as text.
