# Implementation Plan — Dashboard

Task IDs match [task-plan.md](../../../docs/design/task-plan.md). Requires application-tracker T-19 and T-24 and accounts T-15.

- [ ] 1. T-25 Dashboard service, route and templates
  - `DashboardService.build`: one applications query, grouping in fixed status order, `DateViews.classify` and `StalledService.stalled_among` on the loaded rows
  - Status badges with the status tokens and the status name; "Stalled N days" text; empty states; `load_error.html` with retry
  - HTMX out-of-band fragment refresh after each action; 303 to `/` without HTMX
  - Tests: each application in exactly one group; failure shows retry, not the empty state; dashboard stalled set equals `list_stalled` for the same clock; labels, headings and landmarks present; tracker and dashboard work with no MCP client and outbound network blocked
  - _Requirements: DSH-01.1–01.7, DSH-02.1–02.6, DSH-NFR-01.1–01.8, TRK-NFR-01.2_

- [ ] 2. T-28 Demo seed and performance measurement
  - `scripts/seed_demo.py` (synthetic data only); `scripts/measure_dashboard.py` runs the DEC-12 protocol
  - Result written to `docs/verification/dashboard-perf.md`; no performance claim before it exists
  - _Requirements: DSH-NFR-02.1_
