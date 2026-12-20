# Design Document — MCP Access

Architecture and security mechanisms: [design-overview](../../../docs/design/design-overview.md) §2, §6, §7.1. Tool signatures: `tech.md`. Contracts and bounds: DEC-06, DEC-07.

## Overview

A FastMCP server mounted at `/mcp` (Streamable HTTP). Tools authenticate a personal token, validate arguments with the shared Pydantic schemas, call the shared services and return plain data. Wave 1 exposes four tools.

## Components

| Component | Role |
| --- | --- |
| `mcp_server/server.py` | Creates the `FastMCP` instance; registers tools; mounted by `app/main.py`. |
| `mcp_server/auth.py: authenticate(ctx)` | Reads `Authorization: Bearer <token>`, calls `TokenService.verify`, returns `user_id` or raises `AuthenticationError`; runs before any service call (MCP-02.2, 02.4). Rejects requests with a foreign `Origin` or a non-local `Host`. Never reads the session cookie. |
| `mcp_server/tools.py` | The four tools plus `to_tool_error()` mapping of domain exceptions. |
| `TokenService` | `issue(db, user_id, label)` returns the secret once; `verify(secret)` hashes (SHA-256) and looks up an unrevoked row; `revoke(db, user_id, token_id)`; `list(db, user_id)` returns metadata without secrets. Multiple active tokens per user (DEC-07). |
| `routers/tokens.py` | `GET /settings/tokens`, `POST /settings/tokens` (shows secret once), `POST /settings/tokens/{id}/revoke`. A foreign token id → 404 (MCP-01.5). |

## Tool contracts

| Tool | Kind | Arguments (validated) | Returns | Service call |
| --- | --- | --- | --- | --- |
| `list_applications` | read | `status?` in six names; `company?` non-blank; `limit` int 1–100, required | list of `{id, company, role, status, deadline?, notes?, portal_url?}` ordered newest `created_at` first, ties by `id` ascending | `applications.list_applications` (company filter uses `normalize_text` equality) |
| `list_stalled` | read | `min_days?` int 1–365 | list of `{id, company, role, status, status_changed_at}` | `stalled.list_stalled` |
| `list_upcoming` | read | `days` int 1–365, default 7 | list of `{application_id, company, role, kind, date}` | `dates.upcoming` |
| `add_application` | create | `company`, `role`, `status` Saved\|Applied default Saved, `portal_url?`, `deadline?`, `notes?` | `{id, company, role, status, deadline?, notes?, portal_url?}` | `applications.create` |

Rules enforced structurally, not by convention:

- The registry holds exactly these four functions; a test asserts `set(tool_names) == {...}` so adding a tool needs a spec change (MCP-02.5).
- Read tools open a read-only session scope that never commits (MCP-02.6); `add_application` calls only `create` (MCP-02.7).
- The `add_application` description states: "Creates a new application. Show the user the exact company, role and other details and get their approval before calling." (MCP-02.8).
- Tool results are JSON data with fixed keys. No free-text instructions are appended (MCP-02.9).
- Errors: validation → `ToolError("Invalid <argument>: <reason>")`; duplicate → `ToolError("You already track <role> at <company>.")`; auth → `ToolError("Authentication failed.")`; anything else → `ToolError("Something went wrong. Try again.")` with the detail only in a redacted server log.

## Client configuration

`docs/mcp/kiro-mcp.json.example` (and the README) show the Kiro entry: URL `http://localhost:8000/mcp`, header `Authorization: Bearer <YOUR_TOKEN>`, and `autoApprove` listing only the three read tools. `add_application` is intentionally absent so Kiro asks each time. The check required by DEC-14 (call it, see the prompt, decline once, confirm no call reached the server) is recorded in `docs/verification/mcp-approval.md` after it is performed.

## Why a custom server, not an existing one

The workflow is private tracker data owned by HuntFlow; no existing MCP server exposes it. The interface is deliberately small (four tools) so the approval surface and test surface stay small. Gmail access (Wave 3) uses an existing third-party server instead, because inventing a mail connector is out of scope and credentials must stay outside HuntFlow.

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| MCP-01.1–01.6 | `TokenService`, token settings page, one-time display, per-token revoke |
| MCP-02.1–02.9 | `authenticate`, fixed tool registry, read-only scope, description text, data-only results |
| MCP-03–06 | tool table above and DEC-06 bounds in schemas |
| MCP-NFR-01.1–01.3 | hash-only storage, shared redacted error mapping, `user_id` from the token |

## Test notes

Contract tests per tool: valid call, each invalid argument, empty result, ordering ties. Negative tests: missing, malformed, wrong and revoked token; token of user A cannot see user B's applications; registry equals the four names; read tools leave row counts unchanged; unsafe `portal_url` rejected.
