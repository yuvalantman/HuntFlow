# Requirements drafting record — 13 December 2026

AI-assisted draft, later reviewed and approved by the team (see the end of this record). The working tree was initially clean at `4763520` on `main`.

## Evidence reviewed

- Read all ten HuntFlow steering files, both December 7 decision and handoff records, README, and both PlantUML source files. Extracted and read all three pages of the submitted proposal PDF.
- Read the Requirements milestone and rubric (section D) in the official course Final Project Guidelines. HuntFlow's steering and approved decisions determine the product behavior in this draft.

## Drafting decisions and gaps

- Organized the specs by feature ownership. The tracker owns duplicate checks, status transitions, deadlines and stalled rules. Other specs link back to those rules. Accounts owns user isolation and MCP Access owns tool authentication and approval boundaries.
- Reconciled the proposal's single Wave 1 read tool with the approved accounts and four-tool revision, and the original language about periodic discovery with conditional scheduled retrieval and alerts in the steering. Recorded logout from the product scope even though the UML groups signup and login and has no standalone logout use case.
- Documented testable proposals for policies left to the requirements milestone. The choices with user-facing effects include terminal statuses, UTC date boundaries, a status-based stalled clock, token cardinality, scoring and conservative email matching. The [decision record](../requirements/open-decisions.md) captures alternatives and approval status. Source selection and implementation-level client verification are deferred.
- Separated the approved client-side confirmation workflow from the controls HuntFlow can enforce on the server. Kept the consent to access recent email distinct from approval to submit metadata and confirmation of a status change.
- Distinguished replay prevention for pending or resolved suggestion IDs from the privacy consequence of deleting resolved email metadata. The proposal retains no email-derived fingerprint for post-dismissal detection.

## Review and verification

Compared the draft with the approved wave scope, named MCP tools, transition and duplicate rule owners, integration boundaries, negative verification expectations and rubric. Reconciled the status and score boundary cases with the decisions and added cross-references for tracker, MCP and email behavior. No team review or policy approval was represented as complete.

The final documentation checks passed for 39 unique requirement IDs, 207 unique acceptance criteria, all 39 traceability rows, all 73 local links, and all seven approved MCP signatures and wave assignments. The checks also covered the six-state matrix structure, the email snippet cap, Markdown whitespace and the nine-file Git status allowlist. The whitespace check found trailing spaces in the baseline header, which were removed. These checks validate the documentation baseline. Application tests, live Kiro/Gmail verification and performance measurement belong to later phases.

## Review and approval — 14 December 2026

A Claude Code review checked the draft against the steering, the proposal and the course guidelines. All local links, requirement IDs and cited use cases were re-verified.

- The team approved the Wave 1 policies (DEC-01 to DEC-07 and DEC-12) and set the baseline to 1.0. Stretch-wave policies stay Proposed until each wave's design.
- The rubric reference now points to the official course guidelines.
- Known weakness accepted for later: DEC-11 requires the sender domain to equal the portal host, but many portals are hosted on applicant-tracking domains, so most real emails would not match. To be revised before Wave 3 design.
- Date basis changed from UTC to the local date of the computer running HuntFlow (DEC-04, TRK-05), so dates match the user's calendar in the local beta; per-user time zones stay out of scope.
- Use case diagram updated to keep UML in sync: "Sign Up / Log In / Log Out" and a new "Set Stalled Threshold" use case (TRK-06.1).
- Vague wording made measurable: MCP-02.3 tool errors and a single definition of "plain-language" error in ACC-NFR-02.3.
