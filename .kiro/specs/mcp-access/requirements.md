# Requirements Document — MCP Access

## Introduction

A Job Seeker uses their own MCP-connected AI Assistant to review applications and add records. The local beta uses Kiro as the demo MCP client.

## Scope and Priority

Wave 1 — Committed. Every requirement in this spec is Must Have. Approved Wave 2 and 3 tool behaviors are in the owning feature specs and inherit MCP-02 and MCP-NFR-01. Approved by the team for the Requirements milestone, baseline 1.0.

## Actors

Signed-in Job Seeker, external AI Assistant acting as the MCP client.

## Glossary

A personal access token authorizes HuntFlow MCP calls on behalf of its owner. A create tool produces a new record. A read tool has no write side effects.

## Dependencies

ACC-03 and ACC-04 govern invalidation and ownership. TRK-01, TRK-03 through TRK-07 govern the tracker operations. [Technology](../../steering/tech.md#mcp-tools) defines the approved tool signatures.

## Requirements

### Requirement 1 — Create and revoke a personal access token (MCP-01)

**User story** · As a Job Seeker, I want to issue or revoke MCP access so that I can control which client can access my workspace.

#### Acceptance Criteria

1. (MCP-01.1) WHEN a signed-in user requests a personal access token in the web UI, THE HuntFlow System SHALL issue a token owned by that account.
2. (MCP-01.2) WHEN the token is issued, THE HuntFlow System SHALL display its secret once at creation.
3. (MCP-01.3) WHEN a user later views token management, THE HuntFlow System SHALL omit existing token secrets from the response.
4. (MCP-01.4) WHEN the owner revokes a token, THE HuntFlow System SHALL reject subsequent attempts to authenticate with it.
5. (MCP-01.5) IF an operation targets another user's token, THEN THE HuntFlow System SHALL apply ACC-04.
6. (MCP-01.6) WHEN the owner creates or revokes a token, THE HuntFlow System SHALL preserve other active tokens under DEC-07.

### Requirement 2 — Authenticate and constrain tool calls (MCP-02)

**User story** · As a Job Seeker, I want the client limited to approved operations so that call mistakes and untrusted content cannot change existing application records.

#### Acceptance Criteria

1. (MCP-02.1) WHEN a call supplies a valid personal access token, THE HuntFlow System SHALL execute the approved operation in that token owner's context.
2. (MCP-02.2) IF a token is missing, invalid or revoked, THEN THE HuntFlow System SHALL reject the call before accessing or modifying private records.
3. (MCP-02.3) IF tool arguments fail validation, THEN THE HuntFlow System SHALL return a tool error that names the invalid argument and contains no internal details.
4. (MCP-02.4) IF a call fails authentication or argument validation, THEN THE HuntFlow System SHALL return no private records and perform no write.
5. (MCP-02.5) THE HuntFlow System SHALL expose only `list_applications`, `list_stalled`, `list_upcoming` and `add_application` in Wave 1, adding only the tools specified by any implemented stretch wave.
6. (MCP-02.6) WHEN executing a read tool, THE HuntFlow System SHALL leave stored records unchanged.
7. (MCP-02.7) WHEN executing a create tool, THE HuntFlow System SHALL limit its write to creation of the record type specified by that tool and leave existing records unchanged.
8. (MCP-02.8) WHEN publishing metadata for a create tool, THE HuntFlow System SHALL direct the MCP client to show the exact operation details to the user and obtain approval before calling it.
9. (MCP-02.9) WHEN returning a tool result, THE HuntFlow System SHALL present records as data without composing further instructions for the client.

**Client approval and future verification** · In the prescribed Kiro setup, only read tools are eligible for auto-approval. The client shows the exact arguments for `add_application`, `track_posting` and `submit_email_update` and requires explicit approval on every call. The user can decline or review changed arguments before approving. Verify the documented local setup by invoking each enabled create tool, observing its approval prompt and declining once to check that no call is sent. The server authenticates and validates calls independently. See [DEC-14](../../../docs/requirements/open-decisions.md#dec-14) for the deferred integration check.

### Requirement 3 — List applications (MCP-03)

**User story** · As a Job Seeker, I want the assistant to retrieve a filtered list so that I can review the right applications in context.

**Contract** · `list_applications(status?, company?, limit)`, read-only. Filter, limit and ordering semantics are in [DEC-06](../../../docs/requirements/open-decisions.md#dec-06).

#### Acceptance Criteria

1. (MCP-03.1) WHEN a valid call provides a status or company filter, THE HuntFlow System SHALL return only the owner's applications that satisfy all supplied filters.
2. (MCP-03.2) WHEN a valid call omits both filters, THE HuntFlow System SHALL select from all of the owner's applications.
3. (MCP-03.3) WHEN returning the result, THE HuntFlow System SHALL apply the requested limit to the ordered selection and include only the application ID, company, role, status and available deadline, notes and portal URL.
4. (MCP-03.4) IF the status is outside the approved set, the supplied company is blank or the required limit is invalid or missing, THEN THE HuntFlow System SHALL return the input error in MCP-02.
5. (MCP-03.5) IF no records match, THEN THE HuntFlow System SHALL return an empty list.

### Requirement 4 — List stalled applications (MCP-04)

**User story** · As a Job Seeker, I want the assistant to find stalled applications so that it can help me prepare follow-ups for my review.

**Contract** · `list_stalled(min_days?)`, read-only. The default and override follow TRK-06.

#### Acceptance Criteria

1. (MCP-04.1) WHEN a valid call omits `min_days`, THE HuntFlow System SHALL return only the owner's applications flagged by their effective default threshold in TRK-06.
2. (MCP-04.2) WHEN a valid call provides `min_days`, THE HuntFlow System SHALL use that threshold in TRK-06 for the current call only.
3. (MCP-04.3) WHEN a stalled application is returned, THE HuntFlow System SHALL include its application ID, company, role, status and latest qualifying update time.
4. (MCP-04.4) IF `min_days` fails TRK-06 validation, THEN THE HuntFlow System SHALL return the input error in MCP-02.
5. (MCP-04.5) IF no owned applications are stalled under the effective threshold, THEN THE HuntFlow System SHALL return an empty list.

### Requirement 5 — List upcoming deadlines and reminders (MCP-05)

**User story** · As a Job Seeker, I want the assistant to list upcoming dates so that I can plan my next actions.

**Contract** · `list_upcoming(days=7)`, read-only. The day boundaries follow TRK-05. The maximum is in DEC-06.

#### Acceptance Criteria

1. (MCP-05.1) WHEN a valid call omits `days`, THE HuntFlow System SHALL use a seven-day window.
2. (MCP-05.2) WHEN a valid call is made, THE HuntFlow System SHALL return the owner's deadlines and follow-up reminders in the effective date window.
3. (MCP-05.3) WHEN returning a due item, THE HuntFlow System SHALL include the application ID, company, role, item type and due date.
4. (MCP-05.4) IF `days` is outside the accepted whole-day range, THEN THE HuntFlow System SHALL return the input error in MCP-02.
5. (MCP-05.5) IF no owned dates fall within the window, THEN THE HuntFlow System SHALL return an empty list.

### Requirement 6 — Add an application (MCP-06)

**User story** · As a Job Seeker, I want the assistant to prepare and create an application record after I approve the exact details.

**Contract** · `add_application(company, role, status=Saved|Applied, portal_url?, deadline?, notes?)`, create. An omitted status defaults to Saved under DEC-06.

#### Acceptance Criteria

1. (MCP-06.1) WHEN a valid call supplies a company, role and a permitted initial status or its default, THE HuntFlow System SHALL create one owned application under TRK-01 and TRK-03 with any supplied, valid optional fields.
2. (MCP-06.2) IF a supplied initial status is neither Saved nor Applied, or other supplied fields fail TRK-01, TRK-05 or TRK-07 validation, THEN THE HuntFlow System SHALL return the input error in MCP-02.
3. (MCP-06.3) IF TRK-03 detects a duplicate, THEN THE HuntFlow System SHALL return a duplicate tool error and preserve existing records.
4. (MCP-06.4) WHEN creation succeeds, THE HuntFlow System SHALL return the application ID, company, role, status and saved optional fields for the new record.

## Non-Functional Requirements

### Token protection and safe errors (MCP-NFR-01)

1. (MCP-NFR-01.1) THE HuntFlow System SHALL store only hashes of personal access tokens.
2. (MCP-NFR-01.2) WHEN an MCP operation fails, THE HuntFlow System SHALL apply the safe diagnostics requirements in ACC-NFR-02.
3. (MCP-NFR-01.3) IF an MCP call uses a valid token for a different account, THEN THE HuntFlow System SHALL expose only that token owner's records under ACC-04.

## Assumptions and Constraints

Beta deployment is local as documented in [Technology](../../steering/tech.md#deployment). Future setup documentation must describe each enabled tool's purpose, arguments, returned fields and configuration with a token placeholder. The client-prompt check uses a supported client configuration.

## Out of Scope

MCP editing or deletion, application status changes by MCP, sending email, submitting applications, logging in to external portals, triggering posting retrieval, built-in chat and web-hosted assistant connectors.

## Open Questions

[DEC-06](../../../docs/requirements/open-decisions.md#dec-06) sets argument limits, filters, ordering and defaults. [DEC-07](../../../docs/requirements/open-decisions.md#dec-07) sets the token cardinality.
