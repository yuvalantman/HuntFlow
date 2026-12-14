# Requirements Document — Accounts

## Introduction

Accounts give each Job Seeker a private workspace with a web session and control over deletion of their data.

## Scope and Priority

Wave 1 — Committed. Every requirement in this spec is Must Have. Approved by the team for the Requirements milestone, baseline 1.0.

## Actors

Job Seeker, including visitors registering or signing in.

## Glossary

[User](../../steering/domain.md#ownership) owns the records in one workspace. A web session authorizes browser requests. The personal MCP access token has a separate lifecycle in [MCP Access](../mcp-access/requirements.md).

## Dependencies

[Security and privacy steering](../../steering/constraints.md) and [UI steering](../../steering/ui.md) set the cross-cutting constraints.

## Requirements

### Requirement 1 — Register with email and password (ACC-01)

**User story** · As a visitor, I want to create an account so that I can track applications privately.

#### Acceptance Criteria

1. (ACC-01.1) WHEN a visitor submits a valid email and password with an unused account email, THE HuntFlow System SHALL create one account with an empty workspace.
2. (ACC-01.2) IF a required registration field is missing or fails the input policy, THEN THE HuntFlow System SHALL identify the affected field and give a correction.
3. (ACC-01.3) IF the email matches an existing account under the input policy, THEN THE HuntFlow System SHALL reject account creation.
4. (ACC-01.4) WHEN a syntactically valid registration request either creates an account or matches an existing email, THE HuntFlow System SHALL return the same response with sign-in and account-creation guidance.
5. (ACC-01.5) IF a registration attempt is rejected, THEN THE HuntFlow System SHALL leave the account set unchanged.

The criteria that depend on input policy use approved [DEC-01](../../../docs/requirements/open-decisions.md#dec-01).

### Requirement 2 — Sign in and end a web session (ACC-02)

**User story** · As a Job Seeker, I want to sign in and out so that I can control browser access to my workspace.

#### Acceptance Criteria

1. (ACC-02.1) WHEN a Job Seeker submits valid credentials, THE HuntFlow System SHALL establish a web session for that account.
2. (ACC-02.2) IF credentials are missing or invalid, THEN THE HuntFlow System SHALL refuse to establish a session.
3. (ACC-02.3) IF a sign-in attempt uses an unknown email or an incorrect password, THEN THE HuntFlow System SHALL return identical invalid-credentials feedback in both cases.
4. (ACC-02.4) IF a browser requests a private page without a valid session, THEN THE HuntFlow System SHALL direct the visitor to sign in.
5. (ACC-02.5) WHEN a signed-in Job Seeker signs out, THE HuntFlow System SHALL invalidate that web session so it cannot authorize subsequent requests.

### Requirement 3 — Delete an account and its data (ACC-03)

**User story** · As a Job Seeker, I want to delete my account so that I can remove my personal data from HuntFlow.

#### Acceptance Criteria

1. (ACC-03.1) WHEN a signed-in Job Seeker requests account deletion, THE HuntFlow System SHALL request confirmation and describe the account and data that will be removed.
2. (ACC-03.2) WHEN the user cancels confirmation, THE HuntFlow System SHALL retain the account and its data.
3. (ACC-03.3) WHEN the signed-in owner confirms deletion, THE HuntFlow System SHALL remove the account and all its user-owned data as one completed operation.
4. (ACC-03.4) WHEN account deletion completes, THE HuntFlow System SHALL invalidate every web session for that account.
5. (ACC-03.5) WHEN account deletion completes, THE HuntFlow System SHALL invalidate every MCP token for that account.
6. (ACC-03.6) IF account deletion fails before completion, THEN THE HuntFlow System SHALL preserve the account and its data without partial deletion.
7. (ACC-03.7) IF the deleted account's prior credentials are used to sign in, THEN THE HuntFlow System SHALL reject the attempt under ACC-02.

Account data includes applications, reminders, settings and access records, and any implemented Wave 2 profile, match or alert data and Wave 3 suggestions.

### Requirement 4 — Access only owned records (ACC-04)

**User story** · As a Job Seeker, I want my workspace to be isolated so that other users cannot discover or change my information.

#### Acceptance Criteria

1. (ACC-04.1) WHEN an authenticated actor creates a user-owned record through an approved operation, THE HuntFlow System SHALL assign ownership to the authenticated user.
2. (ACC-04.2) WHEN an authenticated actor lists user-owned records, THE HuntFlow System SHALL return only that user's records.
3. (ACC-04.3) IF an authenticated actor requests a record owned by another user, including via an altered identifier, THEN THE HuntFlow System SHALL respond as it would for an absent record.
4. (ACC-04.4) IF an authenticated actor attempts to change or delete a record owned by another user, THEN THE HuntFlow System SHALL leave that record unchanged.
5. (ACC-04.5) IF a private operation is requested without valid authentication for its channel, THEN THE HuntFlow System SHALL withhold private data and state changes.

## Non-Functional Requirements

### Credential and session protection (ACC-NFR-01)

1. (ACC-NFR-01.1) THE HuntFlow System SHALL store passwords only as Argon2 hashes using the approved password library.
2. (ACC-NFR-01.2) WHEN a web session is issued, THE HuntFlow System SHALL use a random session identifier and store only its hash server-side.
3. (ACC-NFR-01.3) WHEN issuing a session cookie, THE HuntFlow System SHALL set `HttpOnly` and `SameSite=Lax`.
4. (ACC-NFR-01.4) WHEN issuing a session cookie over HTTPS, THE HuntFlow System SHALL also set `Secure`.
5. (ACC-NFR-01.5) IF a GET request targets a state-changing action, THEN THE HuntFlow System SHALL leave application state unchanged.
6. (ACC-NFR-01.6) IF a browser request initiated from a different origin attempts a state-changing action, THEN THE HuntFlow System SHALL reject the action even if the browser supplies a valid session cookie.

### Data minimization and safe diagnostics (ACC-NFR-02)

1. (ACC-NFR-02.1) THE HuntFlow System SHALL collect and retain only the data specified for each enabled feature.
2. (ACC-NFR-02.2) THE HuntFlow System SHALL omit personal data, passwords, session identifiers and MCP tokens from logs and errors.
3. (ACC-NFR-02.3) WHEN an operation fails unexpectedly, THE HuntFlow System SHALL return a plain-language error: a message that says what failed and what the user can do next, without stack traces, internal identifiers or secrets. Other criteria that require plain-language messages use this definition.

## Assumptions and Constraints

Email and password are the approved sign-in method. Accessibility and browser form behavior are specified in DSH-NFR-01.

## Out of Scope

OAuth, social login, email verification, password reset, administrator roles, account sharing and data export.

## Open Questions

[DEC-01](../../../docs/requirements/open-decisions.md#dec-01) proposes account-input rules. Cross-site request protection design remains deferred in [DEC-13](../../../docs/requirements/open-decisions.md#dec-13).
