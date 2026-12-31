# Implementation Plan — Application Tracker

Task IDs match [task-plan.md](../../../docs/design/task-plan.md). Requires accounts tasks T-02, T-03, T-04 and T-10.

- [x] 1. T-16 `TransitionRules`
  - Single `ALLOWED` encoding of the DEC-02 matrix; same status is a no-op
  - Parametrized unit test over all 36 cells of the TRK-04 table
  - _Requirements: TRK-04.1, TRK-04.4, TRK-04.5_

- [ ] 2. T-17 `ApplicationService.create`, `get`, `list_applications`
  - Normalized columns written by the service; pre-check plus `UNIQUE(user_id, company_norm, role_norm)`; `IntegrityError` → `DuplicateApplicationError`
  - Run `/ears-to-pytest TRK-03` before starting this task
  - Threaded integration test on a database file, with one session per thread: two concurrent creates of the same pair leave one row
  - _Requirements: TRK-01.1–01.6, TRK-03.1–03.5, TRK-05.6, TRK-07.1–07.2_

- [ ] 3. T-18 `update`, `delete`, `change_status`
  - Partial update sets only supplied fields; explicit `null` clears; `status_changed_at` only on a real change; 409 message names both statuses
  - Tests: a failed update leaves every column as it was; an edit that keeps the same company and role is not a duplicate of itself
  - _Requirements: TRK-02.1–02.6, TRK-04.3–04.6, TRK-05.1–05.6, TRK-07.3, TRK-NFR-01.3_

- [ ] 4. T-19 `DateViews` and `StalledService`
  - Pure `classify` and `stalled_among`, plus `upcoming`, `overdue`, `list_stalled`, `clear_reminder`, `set_threshold`
  - Run `/ears-to-pytest TRK-06` before starting this task
  - Restart test: save applications, statuses, dates and the threshold, dispose the engine, open the same file with a new one and read them all back
  - Fixed-clock tests: window edges (Dec 19 in, Dec 20 out from Dec 13), stalled at 335 h 59 m out and 336 h in; threshold 0, 366 and 1.5 rejected
  - _Requirements: TRK-05.4, TRK-05.7, TRK-05.8, TRK-06.1–06.7, TRK-NFR-01.1_

- [ ] 5. T-24 Application web routes and templates
  - New, detail, edit, status change, delete confirmation, reminder complete, stalled threshold setting
  - Every action works as a plain form with JavaScript off and carries the CSRF token
  - Portal link shows its domain, `target="_blank" rel="noopener noreferrer"`; `<script>` in notes renders as text; `javascript:` URL rejected
  - _Requirements: TRK-01.2, TRK-02.3, TRK-04.2, TRK-07.4, TRK-NFR-02.1–02.3_
