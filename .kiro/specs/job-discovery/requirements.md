# Requirements Document — Job Discovery

## Introduction

Job Discovery retrieves postings from one permitted source, explains how each posting fits a Job Seeker's profile and lets the user track a result.

## Scope and Priority

Wave 2 — Stretch. DSC-01 through DSC-06 and DSC-NFR-01 are Must Have within Wave 2 if selected. DSC-07 and DSC-NFR-02 are Could Have and conditional on selecting scheduled retrieval and in-app alerts. Baseline 1.0. Policies still marked Proposed in the decision record are confirmed before this wave's design.

## Actors

Job Seeker, external Job Source, external AI Assistant using HuntFlow MCP.

## Glossary

See [Domain Context](../../steering/domain.md#discovery-wave-2). An eligible Posting passes provider-data validation and the user's company exclusions. A match is an eligible posting with a score and explanation for the current profile.

## Dependencies

ACC-02 and ACC-04 govern ownership. TRK-01, TRK-03, TRK-04 and TRK-07 govern tracking. MCP-02 and MCP-NFR-01 apply to the two discovery tools. The permitted job source must be approved before Wave 2 design.

## Requirements

### Requirement 1 — Manage the Job Seeker profile (DSC-01)

**User story** · As a Job Seeker, I want to save my skills and preferences so that matches reflect what I am looking for.

#### Acceptance Criteria

1. (DSC-01.1) WHEN the owner saves valid skills, preferred locations, seniority preferences or excluded companies, THE HuntFlow System SHALL store them in that user's profile.
2. (DSC-01.2) WHEN the owner opens their profile, THE HuntFlow System SHALL show the current values, with empty categories allowed.
3. (DSC-01.3) WHEN the owner clears a profile category and saves, THE HuntFlow System SHALL remove the previous values from that category.
4. (DSC-01.4) IF a supplied list entry is blank or has an invalid type, THEN THE HuntFlow System SHALL identify the affected category and preserve the previous profile.

### Requirement 2 — Retrieve postings from one permitted source (DSC-02)

**User story** · As a Job Seeker, I want to retrieve postings from the approved source so that I can find opportunities to track.

#### Acceptance Criteria

1. (DSC-02.1) WHEN an authenticated user requests retrieval from within HuntFlow, THE HuntFlow System SHALL obtain postings from the single approved source subject to DSC-NFR-01.
2. (DSC-02.2) WHEN the source returns valid postings, THE HuntFlow System SHALL make them available for scoring under DSC-03.
3. (DSC-02.3) IF a posting omits the company, role, stable posting identity or valid source link, or a supplied field fails the agreed provider contract, THEN THE HuntFlow System SHALL exclude that record before scoring.
4. (DSC-02.4) WHEN retrieval returns an already-known source posting identity, THE HuntFlow System SHALL maintain a single posting for that identity in the user's discovery results.
5. (DSC-02.5) IF the source responds successfully with no valid postings, THEN THE HuntFlow System SHALL report an empty retrieval result.
6. (DSC-02.6) IF the source is unavailable or returns a response that cannot be read, THEN THE HuntFlow System SHALL report retrieval failure separately from an empty result.
7. (DSC-02.7) IF retrieval fails, THEN THE HuntFlow System SHALL preserve any previously usable results.

The rules for distinguishing malformed records from an unreadable feed and identifying postings are provisional under [DEC-08](../../../docs/requirements/open-decisions.md#dec-08).

### Requirement 3 — Score and explain matches (DSC-03)

**User story** · As a Job Seeker, I want to see why each job scored as it did so that I can decide whether to track it.

Proposed policy in [DEC-09](../../../docs/requirements/open-decisions.md#dec-09). Use the text normalization from TRK-03 for exact comparisons. Within each preference list, count distinct normalized values. Exclude companies before scoring. Round the final sum to the nearest integer, with half points rounded up.

| Factor | Points if matched | Missing data |
| --- | --- | --- |
| Skills | 60 × number of distinct preferred skills present ÷ number of distinct preferred skills | Zero for an empty profile skills list or absent posting skills |
| Preferred location | 25 if any posting location equals any preferred location | Zero if either side has no location values |
| Seniority | 15 if the posting seniority equals a preferred seniority | Zero if either side has no seniority values |

Scores range from 0 to 100. Order matches by score descending, then stable posting identifier ascending for ties. A search minimum is inclusive. The conditional alert threshold in DSC-07 is strict.

| Profile and posting | Expected score |
| --- | ---: |
| One of two preferred skills, preferred location, no seniority data | 55 |
| All preferred skills, a preferred location and preferred seniority | 100 |
| No populated preferences and company is eligible | 0 |
| Company is excluded and all other factors match | Excluded before scoring |

#### Acceptance Criteria

1. (DSC-03.1) IF the normalized company matches an excluded company in the user's profile, THEN THE HuntFlow System SHALL omit the posting before scoring.
2. (DSC-03.2) WHEN the system evaluates an eligible posting, THE HuntFlow System SHALL assign the integer score defined by DEC-09.
3. (DSC-03.3) WHEN returning a score, THE HuntFlow System SHALL explain the matched factors and identify factors with unavailable data where they contributed zero.
4. (DSC-03.4) WHEN identical profile and posting data are evaluated again, THE HuntFlow System SHALL return the same score and factor explanation.
5. (DSC-03.5) WHEN two or more results are listed, THE HuntFlow System SHALL apply the same ordering rule in the web view and MCP.

### Requirement 4 — View matches (DSC-04)

**User story** · As a Job Seeker, I want to review ranked results and reasons so that I can choose which postings to track.

#### Acceptance Criteria

1. (DSC-04.1) WHEN the user opens their match view, THE HuntFlow System SHALL display eligible postings from their retrieved results with company, role, source link, score and explanation.
2. (DSC-04.2) WHEN the user saves an updated profile, THE HuntFlow System SHALL use the saved preferences on the next match view or MCP search.
3. (DSC-04.3) IF no eligible postings are available, THEN THE HuntFlow System SHALL show an empty match state distinct from retrieval failure.

### Requirement 5 — Track a posting as Saved (DSC-05)

**User story** · As a Job Seeker, I want to track a posting in one action so that I can keep it with the rest of my applications.

**MCP contract** · `track_posting(posting_id)`, create. Client approval follows MCP-02.

#### Acceptance Criteria

1. (DSC-05.1) WHEN the user selects Track in the match view or a valid MCP call identifies an eligible posting in that user's results, THE HuntFlow System SHALL create one application in Saved using the posting's company and role via TRK-01 and TRK-03.
2. (DSC-05.2) WHEN tracking succeeds, THE HuntFlow System SHALL return the new application ID, company, role and Saved status.
3. (DSC-05.3) IF the posting ID is missing or malformed, THEN THE HuntFlow System SHALL return an input error.
4. (DSC-05.4) IF the posting is unknown, unavailable to that user or no longer eligible, THEN THE HuntFlow System SHALL report it as not found.
5. (DSC-05.5) IF tracking would create a duplicate application, THEN THE HuntFlow System SHALL report the duplicate under TRK-03 and leave existing records unchanged.

### Requirement 6 — Search existing matches through MCP (DSC-06)

**User story** · As a Job Seeker, I want my assistant to filter existing matches so that I can shortlist postings.

**MCP contract** · `search_matches(keywords?, min_score?, limit)`, read-only. Provisional argument rules are in DEC-06 and DEC-09.

#### Acceptance Criteria

1. (DSC-06.1) WHEN a valid call is made, THE HuntFlow System SHALL search only the owner's previously retrieved eligible postings.
2. (DSC-06.2) WHEN keywords or a minimum score are supplied, THE HuntFlow System SHALL filter results by all supplied criteria.
3. (DSC-06.3) WHEN returning matches, THE HuntFlow System SHALL apply the requested limit after DSC-03 ordering and include each posting ID, company, role, source link, score and explanation.
4. (DSC-06.4) IF the supplied keywords are blank, the minimum score is outside the allowed range or the required limit is invalid or missing, THEN THE HuntFlow System SHALL return the input error in MCP-02.
5. (DSC-06.5) IF no matches satisfy the call, THEN THE HuntFlow System SHALL return an empty list.
6. (DSC-06.6) WHEN the search tool is invoked, THE HuntFlow System SHALL make no external retrieval request.

### Requirement 7 — Schedule retrieval and show in-app alerts (DSC-07)

**User story** · As a Job Seeker, I want optional in-app alerts so that I can see new postings that exceed my matching threshold.

#### Acceptance Criteria

1. (DSC-07.1) WHERE scheduled retrieval and alerts are enabled, THE HuntFlow System SHALL allow the owner to save a valid score threshold.
2. (DSC-07.2) WHERE scheduled retrieval and alerts are enabled, WHEN a configured retrieval run is due, THE HuntFlow System SHALL use the same source and validation rules as DSC-02.
3. (DSC-07.3) WHERE scheduled retrieval and alerts are enabled, WHEN a successful retrieval produces an eligible posting scoring strictly above the user's configured threshold, THE HuntFlow System SHALL show an in-app alert for that posting.
4. (DSC-07.4) WHERE scheduled retrieval and alerts are enabled, THE HuntFlow System SHALL show at most one alert per user and stable posting identity across repeated retrievals.
5. (DSC-07.5) WHERE scheduled retrieval and alerts are enabled, IF retrieval fails, THEN THE HuntFlow System SHALL preserve existing alerts and produce no alerts from that failed run.
6. (DSC-07.6) WHERE scheduled retrieval and alerts are enabled, IF the user submits a threshold outside the accepted range, THEN THE HuntFlow System SHALL identify the allowed range and retain the prior threshold.

## Non-Functional Requirements

### Provider constraints and untrusted data (DSC-NFR-01)

1. (DSC-NFR-01.1) THE HuntFlow System SHALL use one source whose terms explicitly permit programmatic access and the intended processing without a paid key.
2. (DSC-NFR-01.2) WHEN retrieving postings, THE HuntFlow System SHALL remain within the documented source rate limits.
3. (DSC-NFR-01.3) WHEN retaining provider data, THE HuntFlow System SHALL retain only permitted fields needed for the specified workflow, plus the posting source link.
4. (DSC-NFR-01.4) WHEN source terms require attribution, THE HuntFlow System SHALL display the required attribution wherever it displays a posting.
5. (DSC-NFR-01.5) WHEN rendering posting data, THE HuntFlow System SHALL apply TRK-NFR-02.

### Independent conditional retrieval (DSC-NFR-02)

1. (DSC-NFR-02.1) WHILE scheduled retrieval or alerts are disabled or unavailable, THE HuntFlow System SHALL keep manual discovery and the committed Wave 1 journeys usable.

## Assumptions and Constraints

The project records programmatic access, terms, storage, reuse, attribution, rate limits and licensing before provider integration. Tests and the demo use a shareable posting dataset per the [integration rules](../../steering/integrations.md#job-source-wave-2). Tracking a posting creates an internal record, while submitting an application remains the Job Seeker's action.

## Out of Scope

Multiple sources, prohibited scraping, paid access keys, LLM or machine-learning scoring, assistant-triggered retrieval and outbound notifications.

## Open Questions

[DEC-08](../../../docs/requirements/open-decisions.md#dec-08) defers provider selection and proposes validation boundaries. [DEC-09](../../../docs/requirements/open-decisions.md#dec-09) proposes matching and search rules. [DEC-10](../../../docs/requirements/open-decisions.md#dec-10) covers the optional alert rollout and timing.
