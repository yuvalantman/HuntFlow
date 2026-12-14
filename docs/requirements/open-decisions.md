# HuntFlow Requirements Decisions

Decision record, baseline 1.0, approved by the team on 14 December 2026. **Approved** means supported by the proposal, an approved steering revision or team approval of this record. **Proposed** means a stretch-wave policy that is confirmed before that wave's design; the linked criteria are provisional until then. **Deferred** means the decision belongs to a later milestone. **Open** means team input is needed to resolve an unanswered scope or policy question.

| Existing decision | State | Evidence |
| --- | --- | --- |
| Per-user accounts, application tracking and the four approved MCP tools in Wave 1 | Approved | [Product scope](../../.kiro/steering/product.md#scope) and [December 7 decisions](../ai-log/2026-12-07-steering-decisions.md) |
| MCP creates require approval in the client. Email suggestions require a separate confirmation in HuntFlow before changing status. | Approved | [Security constraints](../../.kiro/steering/constraints.md) and [email integration](../../.kiro/steering/integrations.md#gmail-via-the-assistant-wave-3) |
| Wave 2 and Wave 3 are stretch, with Wave 3 after both earlier waves. Scheduled retrieval and alerts are conditional within Wave 2. | Approved | [Product scope](../../.kiro/steering/product.md#scope) |

## DEC-01

**Approved** (14 Dec 2026) · Registration inputs and account identity (ACC-01, ACC-02). Steering establishes email/password authentication and Argon2 without an input policy. Trim surrounding whitespace, require a syntactically valid email address and compare account emails case-insensitively without merging provider-specific aliases. Accept passwords of 12–128 characters without trimming or composition rules. Return the same public registration response after successful creation and a duplicate attempt. It directs users to sign in with their credentials or try another address. This avoids exposing account existence in the registration response. Sign-in uses the same error for unknown account and wrong password. This gives predictable sign-in and duplicate behavior without relying on provider-specific conventions. Case-sensitive local parts and different password bounds would change registration validity, account uniqueness and verification examples.

## DEC-02

**Approved** (14 Dec 2026) · Status matrix and web initial status (TRK-01, TRK-04, DSC-05, EML-02, EML-03). [Domain steering](../../.kiro/steering/domain.md#application-tracker) delegates the matrix. Use the tracker matrix with Saved as the web default and Applied available for jobs already submitted. Forward movement permits a direct Applied-to-Offer transition. Offer remains actionable until Rejected or Withdrawn. Rejected and Withdrawn are terminal. Same-status submission is idempotent. This keeps the lifecycle small and allows a skipped interview stage. An alternative is to allow reopening or retrospectively creating applications in later states, which affects the matrix, stalled behavior and email-confirmation cases. In this draft Offer is the latest positive state in the approved vocabulary. Deciding that an accepted offer needs its own state would be a scope change.

## DEC-03

**Approved** (14 Dec 2026) · Duplicate normalization (TRK-01 through TRK-03, MCP-03, MCP-06, DSC-03, DSC-05). [Domain steering](../../.kiro/steering/domain.md#application-tracker) fixes the per-owner company-and-role key and delegates normalization. Trim and collapse whitespace and apply Unicode case folding, retaining accents and punctuation. Use the resulting pair for comparisons. This handles common accidental variants and preserves distinctions such as “A-Corp” versus “ACorp.” Case-only normalization would accept duplicates caused by spacing. Removing punctuation would merge more employer or role names and change match exclusions, filter behavior and duplicate examples.

## DEC-04

**Approved** (14 Dec 2026) · Deadline and reminder lifecycle (TRK-05, DSH-02, MCP-05, MCP-06). The [domain](../../.kiro/steering/domain.md#application-tracker) distinguishes both dates and [technology](../../.kiro/steering/tech.md#mcp-tools) approves the seven-day MCP default. Use date-only ISO values. "Today" is the local date of the computer running HuntFlow, which in the local beta is the user's own computer, so dates match the user's calendar. Allow historical dates and one active reminder per application, with completion or removal clearing that reminder. Use the same seven-day upcoming window on the dashboard, show overdue items separately and retain recorded dates after terminal status changes until the user removes them. This yields one shared date rule and a simple reminder workflow. Per-user time zones are out of scope for the local beta and would be needed for any hosted deployment. Reminder history or multiple reminders would change display, storage and acceptance examples.

## DEC-05

**Approved** (14 Dec 2026) · Stalled rule and thresholds (TRK-06, DSH-02, MCP-04). [Domain steering](../../.kiro/steering/domain.md#application-tracker) delegates defaults and qualifying updates. Use 14 elapsed 24-hour days by default, with integer thresholds of 1–365 days. Assess Applied and Interviewing only. Count creation or the latest actual status change, whichever is later. Notes, dates, reads and same-status submissions do not reset it. A supplied MCP threshold overrides only that call. This makes inactivity mean lack of hiring progress. Counting notes or reminder completion would change dashboard and MCP results for active follow-up without a status change.

## DEC-06

**Approved** (14 Dec 2026) · MCP arguments and result details (MCP-03 through MCP-06, DSC-06). [Technology steering](../../.kiro/steering/tech.md#mcp-tools) defines tool names, parameter optionality, allowed add statuses and the seven-day upcoming default. Require integer `limit` of 1–100 for both list and search, with no implicit limit. Use an exact status and the TRK-03 normalized whole company name for `list_applications`. Sort that list by newest creation first, with ties ordered by a stable application ID ascending. Accept `days` as an integer from 1 to 365. Default omitted `add_application.status` to Saved and use the returned fields listed in each tool's criteria. These bounds make behavior predictable in the local beta. Partial-company filters, default limits, additional output fields or another range would change the tool contract and verification boundaries.

## DEC-07

**Approved** (14 Dec 2026) · Token cardinality (MCP-01, ACC-03). [Security steering](../../.kiro/steering/constraints.md) establishes creation, one-time display and revocation without specifying cardinality. Permit multiple active personal tokens per account, individually revocable, with no time-based expiry in the local beta. Account deletion invalidates them all. Separate tokens let the user revoke one client without interrupting the others. A single active token or an expiry policy would change issuance, token-management UI and verification cases.

## DEC-08

**Deferred** · Exact job-source selection and provider mapping (DSC-02, DSC-NFR-01). Select the provider before Wave 2 design. Check programmatic access, licensing, cost, attribution, storage/reuse, rate limits and source-link availability. **Proposed** until that review, keep a stable provider posting identifier (or a stable key derived from the provider's source link if provider rules permit it). Require company, role and a valid source link. Treat absent optional matching fields as missing and discard individual malformed records when the remaining response can be read. Keeping previously retrieved results if an entire response is unusable lets the user continue reviewing matches. The chosen provider may change identity or field rules and the related deduplication and failure cases.

## DEC-09

**Proposed** · Scoring, tie-breaking and MCP match queries (DSC-03, DSC-04, DSC-06, DSC-07). [Domain steering](../../.kiro/steering/domain.md#discovery-wave-2) delegates weights and scale. Use the exact-match rules and 60/25/15 score in DSC-03. For keyword search, split the normalized input on spaces and require each token to occur in the normalized company or role text. For example, “acme engineer” matches a role “Data Engineer” at “Acme.” Accept an optional integer `min_score` between 0 and 100 inclusive and use 0 when omitted. Score ties use stable posting ID order. The default allows users to see low-scoring candidates. Looser skill synonyms or different weights would change ranking and score explanations.

## DEC-10

**Deferred** · Optional alert enablement and schedule (DSC-07, DSC-NFR-02). [Product and domain steering](../../.kiro/steering/product.md#scope) make scheduling and alerts conditional. Preserve the approved strictly-above threshold and one-alert-per-user-and-posting policy. **Proposed** if selected, accept a whole-number threshold of 0–100 and require the user to save it before alerts are emitted. Resolve the actual scheduling cadence once the provider rate limits and the local beta's runtime are known. Tighter cadence would affect provider traffic and verification setup.

## DEC-11

**Proposed** · Email validation, conservative matching and repeat handling (EML-01 through EML-03, EML-NFR-01). [Domain steering](../../.kiro/steering/domain.md#email-suggestions-wave-3) requires company and sender-domain matching plus rule-based classification. [Integration steering](../../.kiro/steering/integrations.md#gmail-via-the-assistant-wave-3) fixes the four fields, 500-character cap and removal on resolution.

- Client lookback. Use the most recent 14 elapsed days for user-initiated access. Require a valid sender address, a nonblank subject, a string snippet (which may be empty, at most 500 Unicode code points) and a valid ISO 8601 received timestamp with offset. Measure the limit on submitted snippet content.
- Match. Require the company name as a contiguous whole phrase in the subject or snippet, case-insensitive with whitespace collapsed and punctuation as word separators. Require the sender domain to equal the application portal hostname, comparing case-insensitively and ignoring one leading `www.` on the portal host. Example: a sender at `acme.example` and a subject naming “Acme” qualify for a portal at `https://www.acme.example/jobs`, if exactly one owned application matches. With no usable portal host, or with multiple matching applications at the same company, make no suggestion. This favors precision and can miss mail from applicant-tracking services or applications without a portal link. An approved employer-domain mapping could improve coverage.
- Classify. Use the phrases in EML-02 as the initial dictionary, using the same text normalization as the company phrase. Multiple phrases for one class yield that class. Evidence for multiple distinct classes yields unrelated. This is deliberately small and misses paraphrases.
- Repeat and confirm. Treat matching application ID plus equal values of the four accepted fields (received instant compared in UTC) as a repeat while pending. Treat a suggestion as stale if its application no longer exists or has changed status since suggestion creation. On resolution remove the metadata under EML-NFR-01. The same email can create a fresh suggestion after a dismissal if re-submitted and still applicable. No resolved-email fingerprint is retained. Subsequent confirmation of the original suggestion ID cannot reapply it, and a submission proposing the current status is ignored. Durable replay suppression would need an explicit retention decision.

## DEC-12

**Approved** (14 Dec 2026) · Local performance check (DSH-NFR-02). Seed one owner with 500 applications across the six statuses, 100 dated deadlines and 100 dated reminders spread across overdue and upcoming dates. Use the approved local stack and SQLite on SSD with a machine of at least four logical CPU cores and 8 GB RAM. Measure from sending an authenticated localhost GET to receiving the complete initial HTTP response, excluding browser rendering. After ten warm-up requests, send 100 sequential requests with no concurrent traffic. Target at least 95 responses at or under 500 ms. This keeps the check reproducible for the beta. A browser-rendering target or multi-user workload would need a separate environment and measurement protocol.

## DEC-13

**Deferred** · Request-integrity mechanism and security verification (ACC-NFR-01). Demonstrate rejection of unintended cross-site writes with an authenticated browser during later verification. Select the exact mechanism in Design within the already approved session and HTTP method constraints. The behavioral requirement is independent of that mechanism.

## DEC-14

**Deferred** · Client and Gmail integration verification (MCP-02, EML-01). Document and verify Kiro's actual per-tool approvals for enabled capabilities when configuring the local beta. Select the third-party Gmail MCP server only after reviewing its source, license and permissions. If the chosen client cannot enforce approval for create tools, its configuration is unsuitable for those workflows. HuntFlow's server-side token and data permissions still apply to every call.

## DEC-15

**Open** · Wave 2 and 3 delivery selection (DSC-01 through DSC-07, EML-01 through EML-03). The team still decides whether available time supports each stretch wave and the optional alert feature. Keep Wave 1 independently demonstrable. Wave 3 remains conditional on completion of both earlier waves.
