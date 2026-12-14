# Requirements Document — Dashboard

## Introduction

The dashboard shows the signed-in Job Seeker the status of their applications and the items that need attention.

## Scope and Priority

Wave 1 — Committed. Every requirement in this spec is Must Have. Approved by the team for the Requirements milestone, baseline 1.0.

## Actors

Signed-in Job Seeker.

## Glossary

The status labels, deadlines, follow-up reminders and stalled flags use the [tracker definitions](../application-tracker/requirements.md).

## Dependencies

ACC-02 and ACC-04 govern access. TRK-01, TRK-02, TRK-04, TRK-05 and TRK-06 govern the projected data and the underlying operations.

## Requirements

### Requirement 1 — View and manage applications by status (DSH-01)

**User story** · As a Job Seeker, I want a dashboard grouped by status so that I can see where my applications stand and manage them.

#### Acceptance Criteria

1. (DSH-01.1) WHEN the user opens the dashboard, THE HuntFlow System SHALL show one group for each status defined in TRK-04 using its exact label.
2. (DSH-01.2) WHEN the dashboard displays an application, THE HuntFlow System SHALL place it in exactly one group matching its current status.
3. (DSH-01.3) IF a status group has no applications, THEN THE HuntFlow System SHALL identify that group as empty.
4. (DSH-01.4) IF the user owns no applications, THEN THE HuntFlow System SHALL show an empty dashboard with an action to add an application.
5. (DSH-01.5) WHEN the user views the dashboard, THE HuntFlow System SHALL provide access to application creation and to the view, edit and delete actions for each displayed application.
6. (DSH-01.6) WHEN a dashboard action successfully creates, edits, changes the status of or deletes an application, THE HuntFlow System SHALL refresh the affected dashboard content to reflect the saved state.
7. (DSH-01.7) IF application data cannot be loaded, THEN THE HuntFlow System SHALL display a load failure with a retry action instead of the empty state.

### Requirement 2 — Show due and stalled work (DSH-02)

**User story** · As a Job Seeker, I want to see due dates and stalled applications so that I can decide what to follow up on.

#### Acceptance Criteria

1. (DSH-02.1) WHEN the dashboard loads, THE HuntFlow System SHALL display deadlines and follow-up reminders in the seven-day upcoming window defined by TRK-05 and DEC-04.
2. (DSH-02.2) WHEN the dashboard loads, THE HuntFlow System SHALL identify overdue deadlines and overdue reminders separately from upcoming items.
3. (DSH-02.3) WHEN the dashboard displays a due item, THE HuntFlow System SHALL identify its application, date and item type.
4. (DSH-02.4) WHEN a displayed application is stalled under TRK-06, THE HuntFlow System SHALL show a textual stalled indicator.
5. (DSH-02.5) IF an upcoming or overdue category contains no items, THEN THE HuntFlow System SHALL identify it as empty.
6. (DSH-02.6) WHEN a dashboard action successfully saves a date or inactivity-setting change, THE HuntFlow System SHALL update the related date or stalled indicator in the displayed state.

## Non-Functional Requirements

### Accessible web interactions (DSH-NFR-01)

These criteria apply across the HuntFlow web interface, including enabled stretch features.

1. (DSH-NFR-01.1) THE HuntFlow System SHALL give each form input a visible, programmatically associated label.
2. (DSH-NFR-01.2) THE HuntFlow System SHALL allow all web actions to be completed using the keyboard, with visible focus.
3. (DSH-NFR-01.3) THE HuntFlow System SHALL use semantic headings and landmarks for web page structure.
4. (DSH-NFR-01.4) THE HuntFlow System SHALL present text with contrast of at least 4.5:1 against its background.
5. (DSH-NFR-01.5) THE HuntFlow System SHALL present UI-component indicators with contrast of at least 3:1 against adjacent colors.
6. (DSH-NFR-01.6) WHEN a page conveys a status or priority cue, THE HuntFlow System SHALL communicate its meaning through visible text as well as any color.
7. (DSH-NFR-01.7) IF a form field fails validation, THEN THE HuntFlow System SHALL show a plain-language correction (as defined in ACC-NFR-02.3) beside the relevant field.
8. (DSH-NFR-01.8) WHILE enhanced partial updates are unavailable in the browser, THE HuntFlow System SHALL support the same actions through standard form submission.

### Local dashboard response (DSH-NFR-02)

Target and measurement protocol approved in [DEC-12](../../../docs/requirements/open-decisions.md#dec-12).

1. (DSH-NFR-02.1) WHEN the dashboard is requested under the local reference conditions in DEC-12, THE HuntFlow System SHALL return the complete initial dashboard response in at most 500 ms for at least 95 of 100 measured requests.

## Assumptions and Constraints

The approved [UI guidance](../../steering/ui.md) governs focus, palette, confirmation and validation conventions.

## Out of Scope

Charts, recruitment analytics and advanced reporting.

## Open Questions

None. [DEC-04](../../../docs/requirements/open-decisions.md#dec-04) sets the upcoming window and DEC-12 the performance target.
