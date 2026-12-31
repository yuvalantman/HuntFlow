# HuntFlow Preliminary Task Plan

**Milestone** · Design, 21 December 2026 · Preliminary. The Wave 1 tasks are also written as executable Kiro task lists in `.kiro/specs/{accounts,application-tracker,dashboard,mcp-access}/tasks.md`, using these IDs (Wave 0 sits in the Accounts list). Stretch-wave task lists are written once DEC-15 selects a wave. Each task names the requirements it satisfies and the test that verifies it (test docstrings carry the requirement ID).

Course dates: Skill 28 Dec 2026, Beta 4 Jan 2027, Final 11 Jan 2027. Wave 1 must be demonstrable by the beta. Waves 2 and 3 start only if DEC-15 selects them.

## Wave 0 — Foundation (target 22–23 Dec)

| ID | Task | Depends on | Requirements | Verification |
| --- | --- | --- | --- | --- |
| T-01 | Project skeleton: `pyproject.toml`, `uv.lock`, `app/` and `tests/` layout, ruff, pytest, `.env.example`, `app/config.py` (no signing secret) | — | structure, conventions | `uv run pytest` and `ruff check` pass on an empty suite |
| T-02 | `Clock` protocol and fixed-clock test fixture | T-01 | TRK-05.7, TRK-06.7 | unit |
| T-03 | DB base: SQLAlchemy engine with `foreign_keys=ON`, WAL, `UtcDateTime` type, Alembic setup, transaction helper, lifespan that runs migrations at startup | T-01 | TRK-NFR-01, ACC-03.6 | unit: naive datetime rejected; rollback test |
| T-04 | Shared schema validators: date, portal URL, limits, account input; `normalize_text` | T-01 | TRK-03, TRK-05.6, TRK-07, DEC-01, DEC-06 | unit |
| T-05 | Architecture test: services do not import `fastapi`, `fastmcp`, `jinja2` | T-01 | conventions | unit |
| T-06 | Kiro hooks: after each agent edit run `ruff` and related tests; traceability check after each spec task (added with T-30) | T-01 | AI workflow rubric | hook demonstrated |

## Wave 1 — Committed (target 23 Dec – 3 Jan)

| ID | Task | Depends on | Requirements | Verification |
| --- | --- | --- | --- | --- |
| T-10 | Models and migration 001: users, web_sessions, mcp_tokens (no `last_used_at`), user_settings, applications with constraints and indexes | T-03 | ACC-NFR-01.2, ACC-NFR-02.1, TRK-03.5, TRK-04.1 | integration: constraints reject bad rows; tables hold only the designed columns |
| T-11 | `AccountService` register/authenticate with argon2 and uniform responses | T-10, T-04 | ACC-01, ACC-02.2–02.3, ACC-NFR-01.1 | unit + integration |
| T-12 | `SessionService`, `current_user`, cookie flags, logout, 14-day expiry (D-16) | T-11 | ACC-02.1, 02.4, 02.5, ACC-NFR-01.2–01.4 | integration |
| T-13 | `HostCheckMiddleware` and `CsrfMiddleware` (token + Origin), in the order of design overview §3.1 | T-12 | ACC-NFR-01.5, 01.6, DEC-13 | integration: cross-origin POST rejected; both local origins accepted; foreign Host rejected |
| T-14 | Redacting logger and plain-language error pages | T-15 | ACC-NFR-02 | inspection test of logs and errors |
| T-15 | Base templates, `tokens.css` (palette plus status tokens, D-18), accessibility baseline, sign-up/sign-in/out pages | T-12 | DSH-NFR-01, ui.md | HTML and contrast tests |
| T-16 | `TransitionRules` | T-04 | TRK-04 | unit: 36-cell matrix |
| T-17 | `ApplicationService` create/get/list with duplicate handling | T-10, T-16, T-04 | TRK-01, TRK-03, TRK-05.6, TRK-07 | unit + threaded integration |
| T-18 | `ApplicationService` update/delete, `change_status` | T-17 | TRK-02, TRK-04.3–04.6, TRK-NFR-01.3 | integration |
| T-19 | `DateViews` and `StalledService`, threshold setting | T-17, T-02 | TRK-05, TRK-06, TRK-NFR-01.1 | unit with fixed clock; restart test |
| T-20 | **MCP spike**: FastMCP mounted at `/mcp` with the combined lifespan, one read tool, token verifier carrying `user_id`, Kiro connects through `${HUNTFLOW_TOKEN}` | T-21, T-17 | MCP-02.2, R-01 | recorded in `docs/verification/mcp-approval.md` |
| T-21 | `TokenService` and token settings page | T-12, T-15 | MCP-01, MCP-NFR-01.1 | integration |
| T-22 | MCP token verifier (D-17), Origin guard, error mapping | T-20, T-21 | MCP-02 | MCP negative tests |
| T-23 | Tools `list_applications`, `list_stalled`, `list_upcoming`, `add_application`; registry test; `ask` rule prompts for `add_application` in Supervised and "Approve for me" modes | T-22, T-17, T-19 | MCP-02.5–02.9, MCP-03–06, DEC-14 | MCP contract tests; approval recorded in `docs/verification/mcp-approval.md` |
| T-24 | Application web routes and templates (new, detail, edit, status, delete confirm) | T-18, T-19, T-15 | TRK-01.2, TRK-02, TRK-04.2 | integration |
| T-25 | Dashboard service, routes, HTMX fragments, empty and error states | T-19, T-24 | DSH-01, DSH-02, TRK-NFR-01.2 | integration, including tracker and dashboard with no MCP client and outbound network blocked |
| T-26 | Account deletion page and transaction, cascade test over all tables | T-18, T-21 | ACC-03 | integration |
| T-27 | Cross-user negative suite (web and MCP) | T-23, T-25 | ACC-04, MCP-NFR-01.3 | integration |
| T-28 | `seed_demo.py` and dashboard performance measurement (DEC-12) | T-25 | DSH-NFR-02 | measured result stored; no claim before it exists |
| T-29 | README and committed `.kiro/settings/mcp.json`: setup, run, Kiro MCP configuration with `${HUNTFLOW_TOKEN}`, `ask` rule, known issues | T-23 | rubric A | clean-checkout run |

## Skill (due 28 Dec)

| ID | Task | Depends on | Verification |
| --- | --- | --- | --- |
| T-30 | Custom Skill `ears-to-pytest`: turns a requirement into tests labelled with its EARS criterion IDs and checks the traceability. Used test-first, so it runs before the task that implements the requirement. Rationale: [ears-to-pytest](../skill/ears-to-pytest.md) | T-01 | used on at least two real requirements (TRK-04 before T-16, TRK-07 before T-04); evidence kept in `docs/ai-log/` |

## Wave 2 — Stretch (only if DEC-15 selects it)

| ID | Task | Depends on | Requirements |
| --- | --- | --- | --- |
| T-40 | Decide job source (DEC-08) and record terms in `docs/third-party.md` | Wave 1 | DSC-NFR-01 |
| T-41 | Migration 002, profile service and page | T-10 | DSC-01 |
| T-42 | `JobSource`, `FixtureSource`, mapping, `retrieve` | T-40, T-41 | DSC-02 |
| T-43 | `score` and `matches` | T-41 | DSC-03, DSC-04 |
| T-44 | `track`, `search_matches`, `track_posting` | T-43, T-23 | DSC-05, DSC-06 |
| T-45 | Scheduler and alerts (optional) | T-42, T-43 | DSC-07, DSC-NFR-02 |

## Wave 3 — Stretch, after Waves 1–2

| ID | Task | Depends on | Requirements |
| --- | --- | --- | --- |
| T-50 | Review and choose Gmail MCP server (source, licence, permissions) | Waves 1–2 | EML-01, DEC-14 |
| T-51 | Migration 003, `EmailUpdate` schema, `match`, `classify` | T-44 | EML-02 |
| T-52 | `submit`, `confirm`, `dismiss`, suggestion page | T-51 | EML-02, EML-03 |
| T-53 | `submit_email_update` tool | T-52, T-22 | EML-01.4 |

## Final phase (4–11 Jan)

| ID | Task | Requirements / rubric |
| --- | --- | --- |
| T-60 | Beta: run end to end, tests green, setup instructions tested on a clean checkout, known-issues and remaining-work list | Beta milestone |
| T-61 | Coverage report: at least 80% of `app/services/` | testing.md |
| T-62 | Requirement-to-test traceability summary generated | rubric I |
| T-63 | Slides (7 rows max per slide, no names or university on the PDF) including the six mandatory slides; demo script | Final submission |
| T-64 | Rehearsal and ZIP/backup of the repository | Presentation |

## Dependency view

```mermaid
flowchart LR
  T01[T-01 skeleton] --> T03[T-03 DB base] --> T10[T-10 models]
  T10 --> T11[T-11 accounts] --> T12[T-12 sessions] --> T13[T-13 CSRF]
  T12 --> T15[T-15 base pages] --> T21[T-21 tokens] --> T20[T-20 MCP spike] --> T22[T-22 MCP auth]
  T10 --> T17[T-17 create/list]
  T16[T-16 transitions] --> T17 --> T18[T-18 update/delete/status]
  T17 --> T19[T-19 dates + stalled]
  T17 --> T20
  T22 --> T23[T-23 four tools]
  T17 --> T23
  T19 --> T23
  T15 --> T24
  T18 --> T24[T-24 web routes] --> T25[T-25 dashboard]
  T19 --> T25
  T23 --> T27[T-27 isolation suite]
  T25 --> T27
  T25 --> T28[T-28 perf]
  T23 --> T29[T-29 README]
  T27 --> T60[T-60 beta]
  T29 --> T60
```

## Beta order (one person, 31 December – 4 January)

The Wave 1 tasks sit in four specs. This is the order to run them in, one at a time. *Skill* means: run that command first, approve the plan, commit the failing tests, then start the task.

| Day | Order |
| --- | --- |
| Thu 31 Dec | T-02, T-03, T-05, T-06 (confirm the hooks in Kiro), T-10, T-11 |
| Fri 1 Jan | T-12 (*Skill* `ACC-NFR-01`), T-13, T-15, T-14, T-17 (*Skill* `TRK-03`), T-21, T-20 |
| Sat 2 Jan | T-18, T-19 (*Skill* `TRK-06`), T-24, T-25, T-22, T-23 (*Skill* `MCP-06`) |
| Sun 3 Jan | T-26, T-27 (written with the Skill), T-28, T-29, T-60 |
| Mon 4 Jan | Last fixes and submission |

If time runs short, T-28 moves to the final phase first and is listed as remaining work. T-27 does not move: it proves the isolation the beta claims.

## Waves and rule of progress

Wave 1 is complete when T-10 to T-29 pass their verification and the demo flow works: sign up, add an application by form, add one through Kiro after approving the prompt, change status, see the dashboard and the stalled flag, revoke the token and see Kiro fail, delete the account. Every task that changes behaviour updates its spec and the traceability summary in the same change.
