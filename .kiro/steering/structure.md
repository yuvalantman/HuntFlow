---
inclusion: always
---

# HuntFlow — Project Structure

## Current workspace

- `.kiro/steering/` contains project-wide guidance.
- `diagrams/` contains the editable UML sources and is linked from [diagrams.md](diagrams.md).

## Proposed implementation layout

| Path | Responsibility |
| --- | --- |
| `app/routers/` | HTTP handlers and response shaping. |
| `app/services/` | Tracker and discovery rules independent of HTTP. |
| `app/models/`, `app/schemas/` | Persistence models and interface schemas, respectively. |
| `app/jobs/` | Scheduled work when a feature requires it. |
| `mcp_server/` | HuntFlow MCP tool definitions and validation. Runtime placement is open. |
| `tests/` | Unit and integration tests plus repeatable, shareable fixtures. |
| `docs/data-sources.md` | Terms, attribution, and third-party review records when integrations are selected. |

Follow the naming and testing rules in [conventions.md](conventions.md).
