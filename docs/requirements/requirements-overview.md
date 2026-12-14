# HuntFlow Requirements Overview

**Baseline** · 1.0, approved by the team, 14 December 2026

**Repository baseline** · `476352005a082553015efddc25da0cd8cf0f9b2e`

**Requirements milestone** · 14 December 2026

HuntFlow gives Job Seekers a private workspace for tracking applications, deadlines and follow-ups. An external AI Assistant may use the approved HuntFlow MCP tools. The Job Source participates in Wave 2, and the third-party Gmail MCP server and Gmail participate in Wave 3 via the assistant.

## Feature index and dependencies

| Spec | Wave | Owns | Depends on |
| --- | --- | --- | --- |
| [Accounts](../../.kiro/specs/accounts/requirements.md) | 1 · Committed | Account lifecycle, authentication, ownership, shared privacy | Approved security steering |
| [Application Tracker](../../.kiro/specs/application-tracker/requirements.md) | 1 · Committed | Application fields and lifecycle, duplicates, statuses, dates, stalled rules | Accounts |
| [Dashboard](../../.kiro/specs/dashboard/requirements.md) | 1 · Committed | Status-grouped view, attention states, shared web accessibility | Accounts, Application Tracker |
| [MCP Access](../../.kiro/specs/mcp-access/requirements.md) | 1 · Committed | Personal tokens, shared tool boundaries, four Wave 1 tools | Accounts, Application Tracker, approved MCP client setup |
| [Job Discovery](../../.kiro/specs/job-discovery/requirements.md) | 2 · Stretch | Profile, one source, scoring, two MCP tools, conditional retrieval schedule and alerts | Accounts, Tracker, MCP Access, approved source |
| [Email Suggestions](../../.kiro/specs/email-suggestions/requirements.md) | 3 · Stretch | Consent workflow, limited metadata, classification, confirmation and deletion | Completion of Waves 1–2, Tracker status rules, MCP Access, reviewed Gmail MCP server |

A user can complete the core browser workflow with a local account even without an assistant or external integration. The assistant can read or create records within the approved tool set and its user token's scope. Job applications and emails are personally submitted and sent by the user. Gmail credentials stay with the third-party integration. Local beta and hosted deployment boundaries are recorded in the [deployment diagram](../../diagrams/deployment.puml) and [technology steering](../../.kiro/steering/tech.md#deployment).

## Evidence and precedence

- The [submitted proposal](../proposal/HuntFlow%20Project%20Proposal.pdf) establishes the original scope. The [approved December 7 decisions](../ai-log/2026-12-07-steering-decisions.md) and [product steering](../../.kiro/steering/product.md#scope) record the addition of accounts and further MCP tools. The current tool set includes Wave 2 posting tracking and Wave 3 suggestion submission. The proposal's periodic discovery and alerts are conditional under the current scope. Its expected-value section describes a deadline and reminder on every application. The domain and MCP contracts allow the optional deadline, and follow-up reminders are scheduled by the user.
- The [current use-case diagram](../../diagrams/use-case.puml) connects the Job Seeker, Assistant and Job Source to the main journeys. The deployment diagram shows the local browser, Kiro, HuntFlow and optional external boundaries. Sign up, log in and log out share one use case, and the stalled threshold setting has its own.
- The [course-milestone record](../ai-log/2026-12-07-handoff.md#course-milestones-moodle-2-of-project-grade-lost-per-late-hour-per-milestone-everything-may-be-revised-until-11-jan-2027) is in the HuntFlow repository. The course's official Final Project Guidelines on Moodle define the Requirements milestone and rubric section D.
- Policies delegated to the specs are tracked in [Requirements Decisions](open-decisions.md). Wave 1 policies are approved. Wave 2 and 3 policies marked Proposed are confirmed before that wave's design.

## Traceability

For each row, the acceptance criterion column lists the first and last identifiers in an inclusive range. These are requirements-stage links. Design, tasks and automated test references can be added as those artifacts are produced.

**Source codes** · P2, P3, P5 and P7 refer to proposal sections 2, 3, 5 and 7. R refers to the approved revisions and product steering. D refers to [domain](../../.kiro/steering/domain.md), C to [constraints](../../.kiro/steering/constraints.md), T to [technology](../../.kiro/steering/tech.md), I to [integrations](../../.kiro/steering/integrations.md), U to [UI](../../.kiro/steering/ui.md), and UC to the use-case diagram. The scope and priority columns are independent. Must in a stretch wave is conditional on implementing that wave.

| Requirement | Feature | Wave / Priority | Source and UML use case where applicable | Criteria | Planned verification |
| --- | --- | --- | --- | --- | --- |
| ACC-01 | Accounts | 1 · Must | R, C • UC Sign Up / Log In / Log Out | ACC-01.1–ACC-01.5 | Web integration |
| ACC-02 | Accounts | 1 · Must | R, C • UC Sign Up / Log In / Log Out | ACC-02.1–ACC-02.5 | Web integration |
| ACC-03 | Accounts | 1 · Must | R, C • UC Delete Account and All Data | ACC-03.1–ACC-03.7 | Web and MCP integration |
| ACC-04 | Accounts | 1 · Must | R, C, D • UC AI token ownership note | ACC-04.1–ACC-04.5 | Web and MCP negative paths |
| ACC-NFR-01 | Accounts | 1 · Must | R, C • deployment session and local web boundary | ACC-NFR-01.1–ACC-NFR-01.6 | Storage inspection and HTTP integration |
| ACC-NFR-02 | Accounts | 1 · Must | P7, C | ACC-NFR-02.1–ACC-NFR-02.3 | Diagnostics and data inspection |
| TRK-01 | Tracker | 1 · Must | P5, D • UC Add Application, View and Delete Applications | TRK-01.1–TRK-01.6 | Web and MCP integration |
| TRK-02 | Tracker | 1 · Must | P5, D, U • UC Edit Application, View and Delete Applications | TRK-02.1–TRK-02.6 | Web integration |
| TRK-03 | Tracker | 1 · Must | P5, D • UC Check Duplicate | TRK-03.1–TRK-03.5 | Service boundaries, web/MCP and concurrent integration |
| TRK-04 | Tracker | 1 · Must | P5, D • UC Change Application Status, Validate Transition | TRK-04.1–TRK-04.6 | Service matrix and integration |
| TRK-05 | Tracker | 1 · Must | P5, D • UC Manage Deadlines and Reminders | TRK-05.1–TRK-05.8 | Date boundaries and integration |
| TRK-06 | Tracker | 1 · Must | P5, D • UC Set Stalled Threshold, List Stalled Applications | TRK-06.1–TRK-06.7 | Clock-controlled service and integration |
| TRK-07 | Tracker | 1 · Must | R, D, U • UC Add Application, Edit Application | TRK-07.1–TRK-07.4 | URL validation and web inspection |
| TRK-NFR-01 | Tracker | 1 · Must | P5, P7, R | TRK-NFR-01.1–TRK-NFR-01.3 | Restart, dependency outage and atomicity checks |
| TRK-NFR-02 | Tracker | 1 · Must | P7, R, C, U | TRK-NFR-02.1–TRK-NFR-02.3 | Negative input and browser rendering checks |
| DSH-01 | Dashboard | 1 · Must | P5, D, U • UC View Dashboard | DSH-01.1–DSH-01.7 | Web workflow and failure-path check |
| DSH-02 | Dashboard | 1 · Must | P5, D • UC View Dashboard | DSH-02.1–DSH-02.6 | Clock-controlled web integration |
| DSH-NFR-01 | Dashboard | 1 · Must | U • UC View Dashboard and shared web workflows | DSH-NFR-01.1–DSH-NFR-01.8 | Keyboard, semantic markup and contrast checks |
| DSH-NFR-02 | Dashboard | 1 · Must | Course rubric D, DEC-12 • UC View Dashboard | DSH-NFR-02.1–DSH-NFR-02.1 | Local timed verification |
| MCP-01 | MCP Access | 1 · Must | R, C • UC Manage MCP Token | MCP-01.1–MCP-01.6 | Web and MCP authentication integration |
| MCP-02 | MCP Access | 1 · Must | R, C, T, I • UC AI token and approval note | MCP-02.1–MCP-02.9 | MCP negative paths and Kiro approval review |
| MCP-03 | MCP Access | 1 · Must | R, T • UC List Applications | MCP-03.1–MCP-03.5 | MCP contract checks |
| MCP-04 | MCP Access | 1 · Must | P5, D, T • UC List Stalled Applications | MCP-04.1–MCP-04.5 | MCP contract and threshold boundaries |
| MCP-05 | MCP Access | 1 · Must | R, T • UC List Upcoming Deadlines and Reminders | MCP-05.1–MCP-05.5 | MCP contract and date boundaries |
| MCP-06 | MCP Access | 1 · Must | R, T • UC Add Application | MCP-06.1–MCP-06.4 | MCP contract and duplicate rejection |
| MCP-NFR-01 | MCP Access | 1 · Must | C, T • deployment Bearer-token boundary | MCP-NFR-01.1–MCP-NFR-01.3 | Storage, isolation and diagnostics inspection |
| DSC-01 | Discovery | 2 · Must | P5, D • UC Manage Profile | DSC-01.1–DSC-01.4 | Profile workflow integration |
| DSC-02 | Discovery | 2 · Must | P5, P7, I • UC Retrieve Postings | DSC-02.1–DSC-02.7 | Offline provider fixtures |
| DSC-03 | Discovery | 2 · Must | P5, D • UC View Matches and Reasons | DSC-03.1–DSC-03.5 | Deterministic scoring and explanation fixtures |
| DSC-04 | Discovery | 2 · Must | P5, D • UC View Matches and Reasons | DSC-04.1–DSC-04.3 | Web integration |
| DSC-05 | Discovery | 2 · Must | P5, R, D, T • UC Track a Posting | DSC-05.1–DSC-05.5 | Web and MCP integration |
| DSC-06 | Discovery | 2 · Must | P5, R, T • UC Search Matches | DSC-06.1–DSC-06.6 | MCP contract and no retrieval side effect |
| DSC-07 | Discovery | 2 · Could | P5, R, D • UC Receive Match Alert | DSC-07.1–DSC-07.6 | Clock, threshold and repeat fixtures |
| DSC-NFR-01 | Discovery | 2 · Must | P7, C, T, I • deployment Job Source boundary | DSC-NFR-01.1–DSC-NFR-01.5 | Terms review, rate-limit and rendering checks |
| DSC-NFR-02 | Discovery | 2 · Could | P5, R, I | DSC-NFR-02.1–DSC-NFR-02.1 | Feature-disabled and failure-path verification |
| EML-01 | Email Suggestions | 3 · Must | P2, P5, P7, C, I • UC Submit Email Update note | EML-01.1–EML-01.4 | Client consent review and offline integration |
| EML-02 | Email Suggestions | 3 · Must | P5, D, T, I • UC Submit Email Update | EML-02.1–EML-02.10 | Synthetic email fixture and state checks |
| EML-03 | Email Suggestions | 3 · Must | P5, C, D • UC Review Suggestion, Apply Confirmed Status | EML-03.1–EML-03.8 | Confirmation, dismissal and stale/repeated calls |
| EML-NFR-01 | Email Suggestions | 3 · Must | P7, C, I • deployment Gmail trust boundary | EML-NFR-01.1–EML-NFR-01.5 | Retention and diagnostics inspection |

## Requirements rubric and planned verification

| Rubric area | Evidence at this milestone |
| --- | --- |
| Clarity and appropriate EARS | Requirement headings with stable IDs, user stories and separate numbered EARS criteria |
| Coverage and measurable behavior | Normal and negative cases, status matrix, date boundaries, scoring examples, accessibility thresholds and local performance protocol |
| Priorities, assumptions and scope | Wave labels and feature priorities, acceptance criteria referencing the approved decision record, and the decision record |
| Traceability and reviewability | Links to proposal, approved revisions and use cases above, mapped criteria and planned verification categories |

[Testing steering](../../.kiro/steering/testing.md) governs the later unit and integration suites. Use offline fixtures and synthetic personal data, name the requirement in each test's documentation, and measure at least 80% line coverage of `app/services/`. The negative checks include cross-user access, missing/invalid/revoked tokens, bad arguments, absent MCP mutation tools, per-create client approval, duplicates and invalid transitions on applicable entry points, no status change from email without confirmation, unsafe portal URLs and literal rendering of HTML or instructions. These are future verification expectations. No automated application tests or coverage results exist in this baseline.
