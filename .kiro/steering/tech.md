---
inclusion: always
---

# HuntFlow — Technology

## Stack

| Concern | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12 | Team familiarity; supported by every library below. |
| Web framework | FastAPI | Typed request validation via Pydantic; one app serves the UI, the API and MCP. |
| UI | Jinja2 server-rendered templates + HTMX (served from `app/static/`, no CDN) | No separate frontend build; partial page updates without a JS framework. |
| Database | SQLite via SQLAlchemy 2.x; Alembic migrations | One file, zero setup for reviewers; the ORM keeps queries parameterized. |
| Passwords | `pwdlib` with argon2 | Current recommended hashing scheme. |
| MCP | FastMCP, mounted in the FastAPI app at `/mcp`, Streamable HTTP, Bearer token | Tools call the same services as the UI. Fallback if a client cannot connect over HTTP: a stdio entry point using the same token and services. |
| Packaging | uv, `pyproject.toml`, `uv.lock` | Reproducible, pinned installs. |
| Quality | pytest, pytest-cov, ruff (lint + format) | Standards in `testing.md` and `conventions.md`. |

## Deployment

The beta runs locally: one Python process on `localhost` serves the web UI and `/mcp` and uses one SQLite file. The demo assistant is Kiro on the same computer. Any future hosted deployment must use HTTPS. Diagram: `diagrams.md`.

## MCP tools

| Tool | Wave | Kind |
| --- | --- | --- |
| `list_applications(status?, company?, limit)` | 1 | read |
| `list_stalled(min_days?)` | 1 | read |
| `list_upcoming(days=7)` — deadlines and reminders due | 1 | read |
| `add_application(company, role, status=Saved\|Applied, portal_url?, deadline?, notes?)` | 1 | create |
| `search_matches(keywords?, min_score?, limit)` — already-retrieved postings | 2 | read |
| `track_posting(posting_id)` | 2 | create |
| `submit_email_update(sender_email, subject, snippet, received_at)` — creates a pending suggestion | 3 | create |

Every tool authenticates the token, validates arguments with a Pydantic schema, calls a service, and returns only the token owner's data. Errors are short and contain no internal details. No tool edits, deletes, changes status or triggers job retrieval. Create tools require the user's approval in the client; the documented Kiro configuration auto-approves read tools only (see `constraints.md`).

## Dependencies and licences

- Only permissive licences (MIT, BSD, Apache-2.0, ISC, 0BSD) for code we ship. No GPL/AGPL.
- Add a dependency only when the standard library or an existing dependency cannot do the job; state the reason in the PR.
- Pin through `uv.lock`; update deliberately, not automatically.
- Record each runtime dependency, the job source and the Gmail MCP server with licence or terms in `docs/third-party.md`.

## Open decisions

- Job source (Wave 2): chosen before the Wave 2 design. It must permit programmatic access and need no paid key. Candidates to evaluate: Remotive, Arbeitnow, Adzuna.
- Gmail MCP server (Wave 3): chosen after the review in `integrations.md`.
