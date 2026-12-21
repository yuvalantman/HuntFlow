# Design Document — Dashboard

Architecture and shared mechanisms: [design-overview](../../../docs/design/design-overview.md). Tracker rules: [tracker design](../application-tracker/design.md). Kiro loads the overview with this spec through the `design-context` steering file.

## Overview

A server-rendered page at `GET /` showing six status groups, overdue and upcoming items, and stalled indicators. It reads through the tracker services only and adds no rules.

## Screens and navigation

```mermaid
flowchart LR
  L[Sign in /login] -->|success| D[Dashboard /]
  Reg[Register /register] --> L
  D --> N[New application /applications/new]
  D --> V[Application detail /applications/id]
  V --> E[Edit /applications/id/edit]
  V --> X[Delete confirmation]
  D --> S[Settings: stalled threshold]
  D --> T[Settings: MCP tokens /settings/tokens]
  D --> A[Delete account /account/delete]
  N -->|saved| D
  E -->|saved| V
  X -->|deleted| D
```

Every page shares the header: product name, nav (Dashboard, Settings) and a Sign out button (POST form). Every screen above is reachable by keyboard from the nav or a card (DSH-NFR-01.2).

Dashboard wireframe (layout only; colours from `ui.md` and the status tokens below):

```text
+----------------------------------------------------------------------+
| HuntFlow            [Dashboard]  Settings                 [Sign out] |  <- header/nav, plum
+----------------------------------------------------------------------+
| <h1> Dashboard                                 [ + Add application ] |
|                                                                      |
| <h2> Overdue (2)                    | <h2> Upcoming, next 7 days (3)  |
|  - Acme · Backend Dev · deadline    |  - Globex · Data Eng · reminder |
|    2026-12-18                       |    2026-12-23                   |
|  "No overdue items" when empty      |  "Nothing due" when empty       |
|                                                                      |
| <h2> Saved (4)   <h2> Applied (6)   <h2> Interviewing (2) ...        |
| +----------------+ +----------------+                                |
| | Acme           | | Initech        |   one column per status, in    |
| | Backend Dev    | | QA Engineer    |   order Saved, Applied,        |
| | [Saved]        | | [Applied]      |   Interviewing, Offer,         |
| |                | | Stalled 16 days|   Rejected, Withdrawn          |
| | View Edit Del  | | View Edit Del  |                                |
| | Status [v] [Go]| | Status [v] [Go]|   "No applications" when empty |
| +----------------+ +----------------+                                |
+----------------------------------------------------------------------+
```

On narrow screens the status columns stack vertically in the same order.

## Components and interfaces

| Component | Role |
| --- | --- |
| `routers/dashboard.py: dashboard()` | Calls one `DashboardService.build(db, user_id, clock)`, renders `dashboard.html`. |
| `DashboardService.build` | Loads all of the user's applications in one query (D-13) and groups them by status in the order Saved, Applied, Interviewing, Offer, Rejected, Withdrawn. It passes the same loaded list to the pure functions `DateViews.classify(apps, today, 7)` and `StalledService.stalled_among(apps, threshold, now)`, so there are no further queries and the rules are the ones MCP uses. Returns a `DashboardView` dataclass. |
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

## Status colour tokens (D-18)

`ui.md` delegates the status colours to this design: a separate set that never reuses the accent. The base palette stays as approved: `--color-primary` `#DDE3E8`, `--color-secondary` `#3A0F34`, `--color-accent` `#EAAA00`. Status badges are filled with the token below, carry the status name in **white** text, and sit on cards that use `--color-primary`. The hues are dark and muted so they sit beside the plum without competing with the gold.

| Token | Hex | White text on badge (≥ 4.5:1) | Badge against `--color-primary` card (≥ 3:1) |
| --- | --- | --- | --- |
| `--status-saved` | `#4A5260` | 7.87:1 | 6.08:1 |
| `--status-applied` | `#1D4F7A` | 8.57:1 | 6.62:1 |
| `--status-interviewing` | `#0F5F55` | 7.53:1 | 5.82:1 |
| `--status-offer` | `#2D5F1E` | 7.59:1 | 5.86:1 |
| `--status-rejected` | `#9B2230` | 7.88:1 | 6.09:1 |
| `--status-withdrawn` | `#5C534C` | 7.51:1 | 5.80:1 |

Ratios use the WCAG 2.x relative-luminance formula; the same calculation reproduces `ui.md`'s figures for gold on the light background (1.58:1) and white on gold (2.05:1). The badge always shows the status name, so colour is never the only cue (DSH-NFR-01.6). The "Stalled N days" indicator uses `--color-secondary` text on the card, with no status colour. The T-15 contrast test reads these values from `tokens.css` and fails below the thresholds.

## Error handling

If `DashboardService.build` raises, the router renders `partials/load_error.html` with a retry link instead of the empty state (DSH-01.7). Action errors (`ValidationError`, `InvalidTransitionError`, `DuplicateApplicationError`) return the affected fragment with the message beside the field (DSH-NFR-01.7), or the full page when HTMX is absent.

## Performance (DSH-NFR-02, DEC-12)

One query for applications (`WHERE user_id=:uid`, served by the `(user_id, status)` index) and one for the user's stalled threshold. Grouping, due-item classification and stalled evaluation then run in Python over the loaded rows (at most a few hundred). `scripts/measure_dashboard.py` seeds 500 applications and performs the DEC-12 protocol; the result is recorded in `docs/verification/dashboard-perf.md` once measured. No claim is made before it is run.

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| DSH-01.1–01.4 | `DashboardService.build`, group order, empty states |
| DSH-01.5–01.6 | action links, HTMX out-of-band fragments |
| DSH-01.7 | `load_error.html` with retry |
| DSH-02.1–02.6 | `DateViews.classify`, `StalledService.stalled_among`, textual indicators, fragment refresh |
| DSH-NFR-01.1–01.8 | templates, tokens, status token set, contrast test, form fallback |
| DSH-NFR-02.1 | single-query design, indexes, measurement script |

## Correctness properties

1. The group sizes sum to the number of the user's applications, and each id appears once (DSH-01.2).
2. For the same rows, threshold and clock, the dashboard's stalled set equals `list_stalled`'s result (TRK-06.7).

## Testing strategy

Integration: every application in exactly one group; empty states; simulated service failure shows retry and not the empty state; fixed-clock overdue/upcoming split; dashboard stalled set equals the MCP result. HTML checks: label association, headings, landmarks, each badge contains its status name. Unit: contrast of every token pair in `tokens.css`.
