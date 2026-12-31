---
inclusion: always
---

# HuntFlow — Project Structure

| Path | Responsibility |
| --- | --- |
| `.kiro/steering/` | Persistent project-wide guidance (this folder). |
| `.kiro/specs/<feature>/` | Feature specs: `requirements.md`, `design.md`, `tasks.md`. |
| `.kiro/hooks/` | Kiro hooks. |
| `.kiro/skills/` | Agent Skills, one folder each (`ears-to-pytest`). |
| `app/main.py` | FastAPI app creation, router and `/mcp` mounting. |
| `app/routers/` | HTTP handlers: parse and validate input, call a service, render a template or return JSON. No business rules. |
| `app/services/` | Business rules (tracker, discovery, suggestions). No HTTP or MCP imports. |
| `app/auth/` | Password hashing, sessions, MCP tokens, current-user dependency. |
| `app/models/` | SQLAlchemy models. |
| `app/schemas/` | Pydantic input/output schemas shared by routers and MCP tools. |
| `app/templates/` | Jinja2 templates; `partials/` for HTMX fragments. |
| `app/static/` | CSS (`css/tokens.css` for colours), HTMX, images. |
| `app/jobs/` | Job-source client and scheduled retrieval (Wave 2). |
| `app/integrations/` | Email-update matching and classification (Wave 3). |
| `mcp_server/` | FastMCP tool definitions: authenticate, validate, delegate to services. |
| `migrations/` | Alembic migrations. |
| `tests/unit/`, `tests/integration/`, `tests/fixtures/` | Tests and shareable sample data. |
| `scripts/` | Developer scripts: hook checks, demo seed, measurements. |
| `diagrams/` | PlantUML sources. |
| `docs/third-party.md` | Licence and terms records for dependencies and integrations. |
| `docs/verification/` | Recorded checks and the generated traceability report. |
| `docs/ai-log/` | Records of key AI-assisted decisions. |

Files and modules use `snake_case`; one service module per domain area (e.g. `app/services/applications.py`).
