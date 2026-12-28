---
inclusion: fileMatch
fileMatchPattern: ["tests/**", "**/conftest.py"]
---

# HuntFlow — Testing Standards

- pytest. Unit tests in `tests/unit/` exercise services directly; integration tests in `tests/integration/` go through FastAPI's `TestClient` and the MCP tools against a temporary SQLite database.
- Name tests `test_<behaviour>` and start the docstring with the criterion ID, e.g. `"""TRK-03.1: rejects a duplicate company and role."""`. If the test verifies only part of the criterion, write `TRK-03.1 (partial): …`. A test of a project rule names the steering file instead, e.g. `conventions.md (layers): …`.
- Coverage: at least 80% line coverage of `app/services/`, measured with pytest-cov. Coverage never replaces meaningful assertions.
- No live network: job-source and email data come from shareable fixtures in `tests/fixtures/`. Tests must pass offline and in any order.
- Use synthetic people and companies only; no real personal data.

## Required negative tests

- User A cannot read, change or delete user B's records through the web UI or MCP (expect "not found").
- MCP rejects a missing, wrong or revoked token, and invalid arguments, without leaking data.
- No MCP tool can edit, delete or change status.
- The documented MCP client configuration auto-approves read tools only, never `add_application`, `track_posting` or `submit_email_update`.
- Invalid status transitions and duplicates are rejected on every entry point (web form, `add_application`, `track_posting`).
- An email update never changes status without a confirmed suggestion.
- Unsafe `portal_url` values (e.g. `javascript:`) are rejected; text containing HTML or instructions is stored and shown as plain text.

## AI-generated tests

Review every generated test: it must fail when the rule is broken, assert behaviour rather than mirror the implementation, and use the fixtures above.
