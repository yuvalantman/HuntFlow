# Requirements Document — Application Tracker

## Introduction

The tracker records a Job Seeker's applications, their status and time-sensitive follow-ups. Its rules also govern approved application operations initiated through MCP and stretch features.

## Scope and Priority

Wave 1 — Committed. Every requirement in this spec is Must Have. Approved by the team for the Requirements milestone, baseline 1.0.

## Actors

Job Seeker, external AI Assistant invoking approved create or read tools.

## Glossary

See [Domain Context](../../steering/domain.md#application-tracker). A deadline is an application date. A follow-up reminder is a separate user-scheduled nudge. A qualifying update resets the inactivity interval.

## Dependencies

ACC-04 governs ownership.

## Requirements

### Requirement 1 — Create and view applications (TRK-01)

**User story** · As a Job Seeker, I want to record and view opportunities so that I can keep my job search in one place.

#### Acceptance Criteria

1. (TRK-01.1) WHEN an authenticated actor submits a valid, unique application with a company, role and permitted initial status, THE HuntFlow System SHALL create one owned application containing the submitted fields.
2. (TRK-01.2) WHEN the user opens an owned application, THE HuntFlow System SHALL display its company, role, status and any notes, deadline or portal URL.
3. (TRK-01.3) IF company, role or status is missing or invalid after applying the entry point's defaults, THEN THE HuntFlow System SHALL reject the request and identify the field to correct.
4. (TRK-01.4) WHEN a valid application omits notes, deadline or portal URL, THE HuntFlow System SHALL accept the omission.
5. (TRK-01.5) WHEN the user's application collection is empty, THE HuntFlow System SHALL return an empty collection.
6. (TRK-01.6) IF validation fails, THEN THE HuntFlow System SHALL persist no portion of the attempted write.

Company and role are text and must be nonempty after normalization under TRK-03. Notes, when supplied, are plain text. For web creation, the allowed initial statuses and default are set by [DEC-02](../../../docs/requirements/open-decisions.md#dec-02). MCP-06 and DSC-05 specify the initial statuses for their entry points.

### Requirement 2 — Edit and delete applications (TRK-02)

**User story** · As a Job Seeker, I want to correct or remove applications so that my records reflect what I am tracking.

#### Acceptance Criteria

1. (TRK-02.1) WHEN the owner saves valid edits to an application, THE HuntFlow System SHALL persist the edited fields of that application.
2. (TRK-02.2) IF a requested edit fails validation, including TRK-03 or TRK-04, THEN THE HuntFlow System SHALL retain the entire pre-edit record.
3. (TRK-02.3) WHEN the owner requests deletion, THE HuntFlow System SHALL ask for confirmation and describe the application data that will be lost.
4. (TRK-02.4) WHEN the owner cancels deletion, THE HuntFlow System SHALL retain the application and its associated records.
5. (TRK-02.5) WHEN the owner confirms deletion, THE HuntFlow System SHALL remove the application and its dependent reminder and pending suggestion records, where present, in one completed operation.
6. (TRK-02.6) IF the owner opens an application after its deletion, THEN THE HuntFlow System SHALL report that the record was not found.

### Requirement 3 — Prevent duplicate applications (TRK-03)

**User story** · As a Job Seeker, I want duplicate entries detected so that I can avoid tracking the same company and role twice.

The normalization in [DEC-03](../../../docs/requirements/open-decisions.md#dec-03) trims leading and trailing whitespace, collapses internal runs of Unicode whitespace to a space, and applies Unicode case folding to company and role independently. Punctuation and accents remain significant. For example, ` ACME ` / `Data   Engineer` matches `acme` / `data engineer`.

#### Acceptance Criteria

1. (TRK-03.1) IF a create or edit would produce the same normalized company and role as another application owned by the user, THEN THE HuntFlow System SHALL reject the write.
2. (TRK-03.2) WHEN a duplicate is rejected, THE HuntFlow System SHALL identify the duplicate company-and-role combination as the validation problem without exposing other records.
3. (TRK-03.3) WHEN the owner edits an application without changing its normalized company and role and the edit is otherwise valid, THE HuntFlow System SHALL accept the edit.
4. (TRK-03.4) WHEN the same normalized company and role is used by two different users, THE HuntFlow System SHALL evaluate uniqueness separately for each owner.
5. (TRK-03.5) IF concurrent requests would create a duplicate through the web, `add_application` or `track_posting`, THEN THE HuntFlow System SHALL leave at most one record per owner and normalized pair.

### Requirement 4 — Validate application status (TRK-04)

**User story** · As a Job Seeker, I want status changes validated so that my records reflect a permitted application lifecycle.

The exact status labels are approved. The matrix and initial web status are set by [DEC-02](../../../docs/requirements/open-decisions.md#dec-02). “Same” accepts the submitted value without recording a status change. All columns marked “Reject” are prohibited, including reopening terminal records.

| From / To | Saved | Applied | Interviewing | Offer | Rejected | Withdrawn |
| --- | --- | --- | --- | --- | --- | --- |
| Saved | Same | Allow | Reject | Reject | Reject | Allow |
| Applied | Reject | Same | Allow | Allow | Allow | Allow |
| Interviewing | Reject | Reject | Same | Allow | Allow | Allow |
| Offer | Reject | Reject | Reject | Same | Allow | Allow |
| Rejected | Reject | Reject | Reject | Reject | Same | Reject |
| Withdrawn | Reject | Reject | Reject | Reject | Reject | Same |

#### Acceptance Criteria

1. (TRK-04.1) THE HuntFlow System SHALL use exactly Saved, Applied, Interviewing, Offer, Rejected and Withdrawn as application statuses.
2. (TRK-04.2) WHEN the user creates an application in the web UI, THE HuntFlow System SHALL offer Saved and Applied as the initial status options and preselect Saved.
3. (TRK-04.3) WHEN a user requests a permitted change through the web UI or confirms a valid Wave 3 suggestion, THE HuntFlow System SHALL persist the new status according to the matrix and current persisted status.
4. (TRK-04.4) WHEN the requested status equals the persisted status, THE HuntFlow System SHALL leave the status-change time unchanged.
5. (TRK-04.5) IF the requested status or transition is prohibited, THEN THE HuntFlow System SHALL preserve the original status.
6. (TRK-04.6) IF the transition is rejected, THEN THE HuntFlow System SHALL identify the current and requested statuses and explain that the transition is unavailable.

### Requirement 5 — Record deadlines and follow-up reminders (TRK-05)

**User story** · As a Job Seeker, I want to track both a deadline and a follow-up reminder so that I can plan when to act.

The policy in [DEC-04](../../../docs/requirements/open-decisions.md#dec-04) uses calendar dates in `YYYY-MM-DD`. "Today" is the current local date of the computer running HuntFlow; in the local beta that is the user's own computer. An application has up to one deadline and one active follow-up reminder. Completing a reminder removes that active reminder. Past dates are accepted. Dates earlier than today are overdue. An upcoming window of N days includes today and the next N−1 calendar dates. For example, a seven-day window starting December 13 includes December 19 and excludes December 20. Terminal application status does not remove an explicitly recorded date from these views.

#### Acceptance Criteria

1. (TRK-05.1) WHEN the owner sets or edits a valid application deadline, THE HuntFlow System SHALL store the selected deadline.
2. (TRK-05.2) WHEN the owner removes a deadline, THE HuntFlow System SHALL clear that deadline.
3. (TRK-05.3) WHEN the owner sets or edits a valid follow-up reminder date, THE HuntFlow System SHALL store it as the application's active reminder.
4. (TRK-05.4) WHEN the owner completes or removes the reminder, THE HuntFlow System SHALL clear that active reminder from date views.
5. (TRK-05.5) WHEN the owner changes a deadline or reminder, THE HuntFlow System SHALL preserve the other date.
6. (TRK-05.6) IF a nonempty date does not represent a real calendar day in the accepted format, THEN THE HuntFlow System SHALL reject the write and identify the expected format.
7. (TRK-05.7) WHEN a date view is requested, THE HuntFlow System SHALL classify each deadline and reminder using the same local-date boundaries for all entry points.
8. (TRK-05.8) IF no owned dates fall in the requested category or window, THEN THE HuntFlow System SHALL return an empty result for it.

### Requirement 6 — Identify stalled applications (TRK-06)

**User story** · As a Job Seeker, I want stalled applications identified so that I can decide which employers to follow up with.

[DEC-05](../../../docs/requirements/open-decisions.md#dec-05) defines the eligible statuses as Applied and Interviewing. The inactivity clock starts at creation and resets only on an actual validated status change. The default is 14 elapsed 24-hour days, and accepted user thresholds are whole days from 1 to 365 inclusive. The comparison uses elapsed UTC time. At a threshold of 14, an eligible application becomes stalled exactly 336 hours after its latest qualifying update. `list_stalled(min_days)` overrides the threshold for that call only.

#### Acceptance Criteria

1. (TRK-06.1) WHEN the Job Seeker saves a valid inactivity threshold, THE HuntFlow System SHALL use it as that user's default threshold on subsequent evaluations.
2. (TRK-06.2) IF a threshold is outside the accepted range or is fractional, THEN THE HuntFlow System SHALL reject it without changing the stored preference.
3. (TRK-06.3) WHEN the user has no stored preference and no call-specific override, THE HuntFlow System SHALL use the default in DEC-05.
4. (TRK-06.4) WHEN an eligible application's elapsed inactivity reaches or exceeds the effective threshold, THE HuntFlow System SHALL include it in the stalled result.
5. (TRK-06.5) IF an application's status is ineligible or the elapsed inactivity is below the effective threshold, THEN THE HuntFlow System SHALL exclude it from the stalled result.
6. (TRK-06.6) WHEN a qualifying update or threshold change is persisted, THE HuntFlow System SHALL reflect the recalculated stalled result on the next dashboard or MCP request.
7. (TRK-06.7) WHEN dashboard and MCP evaluations use the same records, threshold and time, THE HuntFlow System SHALL return the same stalled applications.

### Requirement 7 — Use an optional portal link (TRK-07)

**User story** · As a Job Seeker, I want to keep the employer's portal link with the application so that I can return to it.

#### Acceptance Criteria

1. (TRK-07.1) WHEN a user supplies an absolute HTTP or HTTPS portal URL with a host and without embedded credentials, THE HuntFlow System SHALL accept it as the optional portal link.
2. (TRK-07.2) IF a submitted portal URL is malformed, uses another scheme or includes embedded credentials, THEN THE HuntFlow System SHALL reject it and explain the accepted input.
3. (TRK-07.3) WHEN the owner removes the optional portal URL, THE HuntFlow System SHALL clear it.
4. (TRK-07.4) WHEN an application displays a portal link, THE HuntFlow System SHALL show the link's domain and open it in a new tab with `rel="noopener noreferrer"`.

## Non-Functional Requirements

### Persistence and independent operation (TRK-NFR-01)

1. (TRK-NFR-01.1) WHEN HuntFlow restarts after a successful write, THE HuntFlow System SHALL recover the saved applications, statuses, dates and tracker preferences.
2. (TRK-NFR-01.2) WHILE the AI assistant, job source or Gmail integration is absent or unavailable, THE HuntFlow System SHALL keep the web tracker and dashboard usable.
3. (TRK-NFR-01.3) IF a tracker write fails before completion, THEN THE HuntFlow System SHALL retain the pre-operation state of all affected records.

### Untrusted text and portal data (TRK-NFR-02)

1. (TRK-NFR-02.1) WHEN the system renders user-controlled or externally supplied text in any HuntFlow page, THE HuntFlow System SHALL render it as literal text.
2. (TRK-NFR-02.2) WHEN untrusted text is received through any input channel, THE HuntFlow System SHALL process it as data without executing embedded instructions.
3. (TRK-NFR-02.3) THE HuntFlow System SHALL provide no field or operation for storing third-party portal credentials or authenticating to a portal on the user's behalf.

## Assumptions and Constraints

Application records and tracker settings are user-owned. The example identifier TRK-03 in the steering aligns with duplicate handling here.

## Out of Scope

Fuzzy duplicate matching, email/SMS/push reminders, submitting applications, and automated portal login.

## Open Questions

None. The transition matrix, duplicate normalization, date and reminder behavior, and stalled rules are approved in [DEC-02 through DEC-05](../../../docs/requirements/open-decisions.md).
