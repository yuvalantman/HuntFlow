# Design Document — Dashboard

Architecture and shared mechanisms: [design-overview](../../../docs/design/design-overview.md). Tracker rules: [tracker design](../application-tracker/design.md).

## Overview

A server-rendered page at `GET /` showing six status groups, overdue and upcoming items, and stalled indicators. It reads through the tracker services only and adds no rules.

## Components

| Component | Role |
| --- | --- |
| `routers/dashboard.py: dashboard()` | Calls one `DashboardService.build(db, user_id, clock)`, renders `dashboard.html`. |
| `DashboardService.build` | Loads all of the user's applications in one query (D-13), groups by status in the order Saved, Applied, Interviewing, Offer, Rejected, Withdrawn; calls `DateViews.upcoming(7)` and `overdue`, and `StalledService.list_stalled()`; returns a `DashboardView` dataclass. |
| Templates | `dashboard.html`, partials `partials/status_group.html`, `partials/due_items.html`, `partials/app_card.html`. |
| Error view | `partials/load_error.html` with a retry link, rendered when the service raises (DSH-01.7). |

`DashboardView = { groups: dict[Status, list[AppCard]], overdue: list[DueItem], upcoming: list[DueItem], stalled_ids: set[int] }`. Each application appears in exactly one group (DSH-01.2) because grouping iterates once over a list keyed by `status`.

## Partial updates

Each action (create, edit, status change, delete, date or threshold save) posts with HTMX and the router returns the refreshed `status_group` and `due_items` fragments using out-of-band swaps; without HTMX the same route returns a 303 to `/`. Both paths call the same service (DSH-01.6, DSH-02.6, DSH-NFR-01.8).

## Presentation rules (`ui.md`)

- Group headings use the exact status names; an empty group says "No applications" (DSH-01.3). A user with none sees a single empty state with an "Add application" button (DSH-01.4).
- Stalled indicator is the text "Stalled" with a number of days, never colour alone (DSH-02.4, DSH-NFR-01.6). Overdue and upcoming are separate lists with empty messages (DSH-02.2, 02.5).
- Colour tokens come from `tokens.css`; a unit test computes contrast ratios for each text/background token pair (4.5:1) and each component pair (3:1) (DSH-NFR-01.4, 01.5).
- Landmarks: `header`, `nav`, `main`, `h1` per page, `h2` per group; every input has a `<label for>`; focus ring per `ui.md`.

## Performance (DSH-NFR-02, DEC-12)

One query for applications (`WHERE user_id=:uid`, served by the `(user_id, status)` index), one for dates, grouping and stalled evaluation in Python over at most a few hundred rows. `scripts/measure_dashboard.py` seeds 500 applications and performs the DEC-12 protocol; the result is recorded in `docs/verification/dashboard-perf.md` once measured. No claim is made before it is run.

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| DSH-01.1–01.4 | `DashboardService.build`, group order, empty states |
| DSH-01.5–01.6 | action links, HTMX out-of-band fragments |
| DSH-01.7 | `load_error.html` with retry |
| DSH-02.1–02.6 | `DateViews`, `StalledService`, textual indicators, fragment refresh |
| DSH-NFR-01.1–01.8 | templates, tokens, contrast test, form fallback |
| DSH-NFR-02.1 | single-query design, indexes, measurement script |

## Test notes

Integration: every application in exactly one group; empty states; simulated service failure shows retry and not the empty state; fixed-clock overdue/upcoming split. HTML checks: label association, headings, landmarks.
