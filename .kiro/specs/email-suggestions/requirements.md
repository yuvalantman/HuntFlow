# Requirements Document — Email Suggestions

## Introduction

With the Job Seeker's consent, their external AI Assistant can read recent Gmail messages and submit limited metadata to HuntFlow. The user reviews the resulting suggestion in HuntFlow before any application status can change.

## Scope and Priority

Wave 3 — Stretch after completion of Waves 1 and 2. Every requirement in this spec is Must Have within Wave 3 if selected. Baseline 1.0. Policies still marked Proposed in the decision record are confirmed before this wave's design.

## Actors

Job Seeker, external AI Assistant acting as a HuntFlow MCP client, third-party read-only Gmail MCP server, Gmail.

## Glossary

See [Domain Context](../../steering/domain.md#email-suggestions-wave-3). A pending suggestion is an unconfirmed candidate status associated with one owned application. Email metadata is sender address, subject, short snippet and received time.

## Dependencies

ACC-04 governs ownership. MCP-02 and MCP-NFR-01 govern the call and client confirmation. TRK-04 owns status validation and TRK-NFR-02 owns untrusted text. The Gmail MCP integration must be reviewed before use.

## Requirements

### Requirement 1 — Consent to assistant-mediated email access (EML-01)

**User story** · As a Job Seeker, I want control over when the assistant reads email so that my inbox is accessed only with my consent.

The supported client workflow is user request, explicit consent for a read-only request covering recent email, review of the exact outgoing metadata, then explicit approval of the HuntFlow create call. If the user declines either action, the corresponding client request stops. The third-party review covers source, license and permissions. Future README instructions are the basis for checking only read-only access is requested and the workflow stops when consent is declined. See DEC-11 and DEC-14.

#### Acceptance Criteria

1. (EML-01.1) WHERE Wave 3 is enabled, THE HuntFlow System SHALL accept email input only via the authenticated `submit_email_update` operation using the approved metadata fields.
2. (EML-01.2) WHILE the Gmail integration is unavailable or not configured, THE HuntFlow System SHALL keep the tracker usable.
3. (EML-01.3) THE HuntFlow System SHALL perform no direct Gmail connection or background inbox scan.
4. (EML-01.4) THE HuntFlow System SHALL publish `submit_email_update` as a create tool under MCP-02, indicating that the client must show the exact metadata and obtain approval before submission.

The MCP token proves the HuntFlow account context. The Gmail access consent and approval steps belong to the respective client workflows.

### Requirement 2 — Validate and classify an email update (EML-02)

**User story** · As a Job Seeker, I want relevant email updates matched to my applications so that ambiguous email cannot create misleading suggestions.

**MCP contract** · `submit_email_update(sender_email, subject, snippet, received_at)`, create. The snippet limit of 500 characters is approved. Matching, classification precedence and other validation below use proposed [DEC-11](../../../docs/requirements/open-decisions.md#dec-11).

| Classification | Example positive subject or snippet phrase | Suggested status |
| --- | --- | --- |
| Interview invitation | “invite you to interview”, “schedule an interview” | Interviewing |
| Rejection | “will not be moving forward”, “will not proceed with your application” | Rejected |
| Offer | “pleased to offer you”, “extend an offer” | Offer |
| Unrelated | No indicative phrase or phrases from multiple classes | None |

#### Acceptance Criteria

1. (EML-02.1) IF submission omits a required field, includes an unapproved field, supplies an invalid sender address or timestamp, or exceeds the 500-character snippet limit, THEN THE HuntFlow System SHALL reject the update before creating a suggestion.
2. (EML-02.2) WHEN a valid email update is submitted, THE HuntFlow System SHALL consider only the token owner's applications under ACC-04.
3. (EML-02.3) WHEN the system evaluates application matching, THE HuntFlow System SHALL require both the normalized company-name phrase in the subject or snippet and the approved sender-domain match defined in DEC-11.
4. (EML-02.4) IF zero or more than one owned application matches, THEN THE HuntFlow System SHALL return a no-match or ambiguous-match outcome without creating a suggestion.
5. (EML-02.5) WHEN exactly one application matches, THE HuntFlow System SHALL classify the submitted text by deterministic phrase rules, using the classes in the table.
6. (EML-02.6) IF an update is classified as unrelated or its target status equals the application's current status, THEN THE HuntFlow System SHALL return a no-suggestion outcome without retaining the email fields.
7. (EML-02.7) IF exactly one application matches and the class proposes a different status that is invalid under TRK-04, THEN THE HuntFlow System SHALL return a no-suggestion outcome without retaining the email fields.
8. (EML-02.8) WHEN exactly one application matches and the class proposes a valid different status, THE HuntFlow System SHALL create one pending suggestion containing that proposed status and return the suggestion ID and proposed status.
9. (EML-02.9) IF the same email metadata is submitted again for the same application while its suggestion is pending, including overlapping submissions, THEN THE HuntFlow System SHALL return the existing suggestion outcome and retain a single pending suggestion.
10. (EML-02.10) WHEN email submission is processed, THE HuntFlow System SHALL preserve the application's status.

### Requirement 3 — Review, confirm or dismiss a suggestion (EML-03)

**User story** · As a Job Seeker, I want to review suggestions and explicitly decide which to apply so that I control my application's status.

#### Acceptance Criteria

1. (EML-03.1) WHEN the user opens the suggestion view, THE HuntFlow System SHALL show only that user's pending suggestions with the linked application, suggested status and retained email metadata.
2. (EML-03.2) IF the user has no pending suggestions, THEN THE HuntFlow System SHALL show an empty suggestion state.
3. (EML-03.3) WHEN the owner explicitly confirms a pending suggestion whose application status has not changed since suggestion creation and whose transition is valid under TRK-04, THE HuntFlow System SHALL apply the status change and resolve the suggestion in one completed operation.
4. (EML-03.4) IF confirmation targets a pending suggestion whose application status has since changed or whose transition is no longer valid, THEN THE HuntFlow System SHALL report that confirmation is unavailable and leave the application unchanged.
5. (EML-03.5) WHEN the owner dismisses a pending suggestion, THE HuntFlow System SHALL resolve it without changing the application.
6. (EML-03.6) IF a suggestion has already been resolved or removed, THEN THE HuntFlow System SHALL reject subsequent attempts to apply it without a status change.
7. (EML-03.7) IF successful confirmation cannot complete, THEN THE HuntFlow System SHALL preserve the previous application status and pending suggestion.
8. (EML-03.8) IF a user tries to view or act on a suggestion they do not own, THEN THE HuntFlow System SHALL apply ACC-04.

## Non-Functional Requirements

### Email-data minimization (EML-NFR-01)

1. (EML-NFR-01.1) THE HuntFlow System SHALL store no Gmail credentials or full email body.
2. (EML-NFR-01.2) WHILE an email-derived suggestion is pending, THE HuntFlow System SHALL retain only the approved email fields needed for review and the associated suggestion data.
3. (EML-NFR-01.3) WHEN confirmation or dismissal completes, THE HuntFlow System SHALL remove all retained email fields and the resolved suggestion, retaining only the resulting application status change if confirmed.
4. (EML-NFR-01.4) IF an update is rejected, unmatched, ambiguous or unrelated, THEN THE HuntFlow System SHALL retain no email fields from that submission.
5. (EML-NFR-01.5) WHEN handling email text, THE HuntFlow System SHALL apply TRK-NFR-02 and ACC-NFR-02.

## Assumptions and Constraints

Future testing and demo use synthetic email data via the same tool. [Integration steering](../../steering/integrations.md#gmail-via-the-assistant-wave-3) governs the Gmail MCP review and README evidence. Matching and stale-suggestion conditions remain provisional under DEC-11.

## Out of Scope

Email sending, automatic inbox scanning, full-message retention, background status changes and LLM classification.

## Open Questions

[DEC-11](../../../docs/requirements/open-decisions.md#dec-11) proposes the match policy, read window, class rules and replay behavior. [DEC-14](../../../docs/requirements/open-decisions.md#dec-14) covers verifying the approved third-party and client configuration.
