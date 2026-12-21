# Design Document — Accounts

Cross-cutting architecture, data model and security mechanisms: [design-overview](../../../docs/design/design-overview.md) §3.1 (middleware order), §6 (security), D-03, D-16. Kiro loads the overview with this spec through the `design-context` steering file. This file covers only the Accounts feature.

## Overview

Email/password accounts with server-side web sessions, per-user isolation and full deletion. Implemented by `app/services/accounts.py`, `app/auth/`, `app/routers/accounts.py` and templates under `app/templates/accounts/`.

## Components and interfaces

| Component | Role |
| --- | --- |
| `AccountService.register(db, email, password)` | Validate (DEC-01), normalize email, hash with argon2, insert `users` and `user_settings`. Returns a result that is the same for new and existing emails (ACC-01.4). |
| `AccountService.authenticate(db, email, password)` | Look up `email_norm`; verify with `pwdlib` (`PasswordHash.recommended()`, argon2) or, if absent, against a dummy hash built once at startup, so timing and message match (ACC-02.3). |
| `SessionService.issue / validate / destroy / destroy_all(user_id)` | 32-byte random id, SHA-256 stored, random CSRF token stored with the session, 14-day absolute expiry (D-16); an expired session is deleted on its next use. |
| `current_user` dependency | Reads cookie, validates session, returns `User` or redirects to sign-in (ACC-02.4). |
| `HostCheckMiddleware` | Rejects any `Host` other than `localhost:<port>` or `127.0.0.1:<port>`; tests add `testserver` through `HUNTFLOW_ALLOWED_HOSTS` (overview §3.1). |
| `CsrfMiddleware` | For non-GET/HEAD/OPTIONS: requires the matching `csrf_token` (form field or `X-CSRF-Token` header, sent by HTMX through `hx-headers`) and an `Origin` (or, if absent, `Referer`) equal to `http://localhost:<port>` or `http://127.0.0.1:<port>` (ACC-NFR-01.6, D-03). Not applied to `/mcp`. |
| `AccountService.delete_account(db, user_id)` | One transaction deleting the `users` row; cascades remove everything (ACC-03.3–03.6). |

## Interfaces (HTTP)

| Method and path | Purpose | Success | Errors |
| --- | --- | --- | --- |
| `GET /register`, `POST /register` | Sign up | 200 with the same guidance for new/existing email | 422 field errors |
| `GET /login`, `POST /login` | Sign in | 303 to `/`, sets cookie | 401 identical message for unknown email and wrong password |
| `POST /logout` | Sign out | 303 to `/login`, session deleted | — |
| `GET /account/delete` | Confirmation page listing what is removed | 200 | redirect if unauthenticated |
| `POST /account/delete` | Delete after confirmation | 303 to `/register`, all sessions gone | 500 page, nothing deleted |

Sign out and delete are POST only (ACC-NFR-01.5).

## Data models

Tables `users`, `web_sessions`, `user_settings` (overview §4). Email stored only as `email_norm`; no display email is kept. Login throttling was considered and not adopted for the local beta, so no failed-attempt state is stored (overview §6, R-12).

## Correctness properties

1. No service function returns a record whose `user_id` differs from its argument (ACC-04.2).
2. Deleting a user leaves zero rows referencing that user in any table (ACC-03.3), checked by a test that inspects every table after deletion.
3. A session id never appears in the database in plaintext (ACC-NFR-01.2).

## Error handling

`ValidationError` → 422 beside the field; `AuthenticationError` → redirect or 401 with the generic message; unexpected failure during deletion rolls back (ACC-03.6).

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| ACC-01.1–01.5 | `register`, DEC-01 validators, `UNIQUE(email_norm)`, uniform response |
| ACC-02.1–02.5 | `authenticate`, `SessionService`, `current_user`, `destroy` |
| ACC-03.1–03.7 | confirmation page, `delete_account`, cascade, `destroy_all`, token rows cascade, login rejects unknown user |
| ACC-04.1–04.5 | `user_id` in all services; foreign id → `NotFoundError`; separate auth channels |
| ACC-NFR-01.1–01.6 | `pwdlib` argon2, hashed session id, cookie flags, POST-only actions, `CsrfMiddleware` |
| ACC-NFR-02.1–02.3 | redaction logging filter, plain-language error templates |

## Testing strategy

Integration tests with `TestClient`: cross-user access returns 404 for every owned-record route; a POST with a valid cookie but a foreign `Origin`, or without the CSRF token, is rejected and changes nothing; a POST from `127.0.0.1` and from `localhost` both pass; a foreign `Host` is rejected; a session past its 14-day expiry (fixed clock) redirects to sign-in; registration responses for existing and new email are equal in content.
