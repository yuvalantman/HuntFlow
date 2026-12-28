# Implementation Plan — Accounts

Task IDs match [task-plan.md](../../../docs/design/task-plan.md). Wave 0 foundation lives here because Accounts is built first. Every test docstring names the criterion ID it verifies (`testing.md`).

- [ ] 1. T-01 Project skeleton
  - `pyproject.toml`, `uv.lock`, `app/` and `tests/` layout per `structure.md`, ruff, pytest, pytest-cov
  - `app/config.py` (Pydantic Settings: `HUNTFLOW_DB_PATH`, `HUNTFLOW_BASE_URL`, `HUNTFLOW_ALLOWED_HOSTS`) and `.env.example` with placeholders only; no signing secret
  - Done when `uv run pytest` and `uv run ruff check` pass on an empty suite
  - _Requirements: structure.md, conventions.md_

- [ ] 2. T-02 `Clock` protocol with `SystemClock` and a `FixedClock` test fixture
  - _Requirements: TRK-05.7, TRK-06.7_

- [ ] 3. T-03 Database base
  - SQLAlchemy engine with `PRAGMA foreign_keys=ON` and WAL on every connection, `UtcDateTime` column type rejecting naive datetimes, transaction helper, Alembic setup
  - App lifespan that runs `alembic upgrade head` at startup (design overview §4.3)
  - Tests: naive datetime rejected; an exception inside the helper commits nothing
  - _Requirements: TRK-NFR-01.1, TRK-NFR-01.3, ACC-03.6_

- [ ] 4. T-04 Shared validators and `normalize_text`
  - Date (`YYYY-MM-DD` only), portal URL, DEC-06 limits, notes length 5000, account input (DEC-01)
  - Unit tests with the DEC-01 and DEC-03 examples
  - _Requirements: TRK-03, TRK-05.6, TRK-07.1, TRK-07.2, ACC-01.2_

- [ ] 5. T-05 Architecture test: `app/services` imports neither `fastapi`, `fastmcp` nor `jinja2`
  - _Requirements: conventions.md (layers)_

- [ ] 6. T-06 Kiro hooks: on save in `app/**` or `tests/**` run `ruff check` and related tests; the after-task traceability hook already exists (T-30), confirm it runs
  - _Requirements: conventions.md (workflow)_

- [ ] 7. T-10 Models and migration 001
  - `users`, `web_sessions`, `mcp_tokens` (no `last_used_at`), `user_settings`, `applications` with the constraints and indexes in design overview §4.2
  - Integration tests: each constraint rejects a bad row; each table holds only the designed columns
  - _Requirements: ACC-NFR-01.2, ACC-NFR-02.1, TRK-03.5, TRK-04.1, MCP-NFR-01.1_

- [ ] 8. T-11 `AccountService.register` and `authenticate`
  - `pwdlib` `PasswordHash.recommended()` (argon2); dummy hash built once in the lifespan; uniform registration response
  - _Requirements: ACC-01.1–01.5, ACC-02.2, ACC-02.3, ACC-NFR-01.1_

- [ ] 9. T-12 `SessionService`, `current_user`, cookie flags, sign out
  - 32-byte id, SHA-256 stored, random CSRF token per session, 14-day absolute expiry (D-16), deleted on logout
  - Test with `FixedClock`: an expired session redirects to sign-in
  - _Requirements: ACC-02.1, ACC-02.4, ACC-02.5, ACC-NFR-01.2–01.4_

- [ ] 10. T-13 `HostCheckMiddleware` and `CsrfMiddleware`
  - Middleware order per design overview §3.1; allowed origins `http://localhost:<port>` and `http://127.0.0.1:<port>`; `/mcp` skipped by session and CSRF
  - Tests: foreign `Origin` with a valid cookie rejected; missing CSRF token rejected; both local origins accepted; foreign `Host` rejected; GET never changes state
  - _Requirements: ACC-NFR-01.5, ACC-NFR-01.6, DEC-13_

- [ ] 11. T-14 Redacting logger and plain-language error pages
  - _Requirements: ACC-NFR-02.2, ACC-NFR-02.3_

- [ ] 12. T-15 Base templates, `tokens.css` (palette plus the six status tokens), sign-up, sign-in and sign-out pages
  - Unit test computes contrast for every token pair in `tokens.css` (4.5:1 text, 3:1 components)
  - _Requirements: DSH-NFR-01.1–01.7, ui.md_

- [ ] 13. T-26 Account deletion
  - Confirmation page listing what is removed; one-transaction delete; `destroy_all` sessions; token rows cascade
  - Test inspects every table after deletion; injected failure leaves everything in place
  - _Requirements: ACC-03.1–03.7_

- [ ] 14. T-27 Cross-user negative suite (web and MCP)
  - Depends on mcp-access T-23 and dashboard T-25
  - _Requirements: ACC-04.1–04.5, MCP-NFR-01.3_
