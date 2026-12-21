# Design Document — Job Discovery (Wave 2, stretch)

Interface-level design. It is confirmed and detailed before implementation once DEC-08 (source) and DEC-15 (delivery) are decided. Architecture and shared mechanisms: [design-overview](../../../docs/design/design-overview.md). Kiro loads the overview with this spec through the `design-context` steering file.

## Overview

Profile, manual retrieval from one permitted source, deterministic scoring with plain-language reasons, tracking a posting as Saved, an MCP search tool, and (only if selected) scheduled retrieval with in-app alerts.

## Components

| Component | Role |
| --- | --- |
| `services/profile.py` | `get`, `save(db, user_id, ProfileData)`; blank or mistyped entries rejected with the category named; failed save keeps the previous profile (DSC-01.4). |
| `jobs/source.py: JobSource` protocol | `fetch() -> list[RawPosting]`. One implementation chosen after DEC-08, plus `FixtureSource` reading `tests/fixtures/` for tests and the demo. |
| `jobs/mapping.py` | Maps `RawPosting` to `PostingData`, drops records lacking company, role, stable id or valid `source_url` (DSC-02.3). |
| `services/discovery.py: retrieve(db, user_id)` | Fetch, map, upsert by `(user_id, source_id)` (DSC-02.4); returns `Retrieved(count)` or raises `SourceUnavailable`; failure leaves earlier rows untouched (DSC-02.7); empty valid result is reported as empty, not failure (DSC-02.5, 02.6). Rate limit enforced by a minimum interval between calls. |
| `services/scoring.py: score(posting, profile) -> Score(value, reasons)` | Pure function, DSC-03 table: skills 60 × matched ÷ preferred, location 25, seniority 15; excluded company removed before scoring; each missing-data factor listed with 0. |
| `services/discovery.py: matches(db, user_id, keywords?, min_score?, limit)` | Scores stored postings, filters by tokens (DEC-09), sorts by score descending then posting id; one ordering function shared by web and MCP (DSC-03.5). |
| `services/discovery.py: track(db, user_id, posting_id)` | Loads an eligible posting owned by the user, calls `applications.create` with status Saved (inherits duplicate rule, DSC-05.5). |
| `mcp_server/tools.py` | `search_matches(keywords?, min_score?, limit)` read; `track_posting(posting_id)` create with approval text. Neither triggers retrieval (DSC-06.6). |
| `jobs/scheduler.py` (only if DEC-15 selects alerts) | In-process asyncio task; per due run calls `retrieve`, then creates `alerts` for scores strictly above the threshold; `UNIQUE(user_id, posting_id)` guarantees one alert per posting (DSC-07.4). |

## Data

`profiles`, `postings`, `alerts`, `user_settings.alert_threshold` (overview §4). Only fields needed for matching plus `source_url` are kept (DSC-NFR-01.3).

## Web routes

`GET/POST /profile`, `POST /discovery/retrieve`, `GET /matches`, `POST /matches/{posting_id}/track`, `GET /alerts` (if enabled). Attribution text is rendered in `matches.html` if the chosen source requires it (DSC-NFR-01.4).

## Design risks specific to this wave

- Provider terms or response shape change the identity and field rules (DEC-08): isolated behind `JobSource` and `mapping.py`.
- Untrusted posting text: rendered through autoescape; no HTML ever stored as markup (DSC-NFR-01.5).

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| DSC-01 | `profile` service, profile page |
| DSC-02, DSC-NFR-01 | `JobSource`, `mapping`, `retrieve`, rate limit, attribution |
| DSC-03 | `scoring.score`, exclusion before scoring |
| DSC-04 | `matches`, match view and empty/failure states |
| DSC-05 | `track`, web button, `track_posting` |
| DSC-06 | `search_matches`, no network use |
| DSC-07, DSC-NFR-02 | `scheduler`, `alerts` table, feature flag |
