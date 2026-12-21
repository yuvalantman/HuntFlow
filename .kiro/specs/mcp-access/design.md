# Design Document — MCP Access

Architecture and security mechanisms: [design-overview](../../../docs/design/design-overview.md) §2, §6, §6.1, §7.1, §8. Tool signatures: `tech.md`. Contracts and bounds: DEC-06, DEC-07. Kiro loads the overview with this spec through the `design-context` steering file.

## Overview

A FastMCP 2.x server (`fastmcp` package) mounted at `/mcp` (Streamable HTTP). A token verifier authenticates the personal token before any tool runs; tools validate arguments with the shared Pydantic schemas, call the shared services and return plain data. Wave 1 exposes four tools.

## Architecture

`app/main.py` mounts `mcp.http_app(path="/")` at `/mcp` and combines its lifespan with the app lifespan (overview §8, D-08). Requests pass `HostCheckMiddleware`, then the `/mcp` Origin check and the token verifier, then the tool. Web session and CSRF middleware skip `/mcp`.

## Components and interfaces

| Component | Role |
| --- | --- |
| `mcp_server/server.py` | Creates `FastMCP("HuntFlow", auth=HuntFlowTokenVerifier())`; registers tools; exposes `mcp_app` for mounting. |
| `mcp_server/auth.py: HuntFlowTokenVerifier` | FastMCP `TokenVerifier` subclass. `verify_token(token)` calls `TokenService.verify`; returns an `AccessToken` with the owner's `user_id` in its claims, or `None`, in which case FastMCP replies 401 and no tool runs (MCP-02.2, 02.4, D-17). Never reads the session cookie. |
| `mcp_server/auth.py: current_user_id()` | Reads `user_id` from `get_access_token()`. Fallback if the spike shows claims cannot carry it: read the header with `get_http_headers(include={"authorization"})` (the plain call strips `authorization`) and verify it the same way. |
| `mcp_server/guard.py` | Rejects a present `Origin` header that is not an allowed local origin (MCP Streamable HTTP DNS-rebinding rule). `Host` is checked app-wide by `HostCheckMiddleware`. |
| `mcp_server/tools.py` | The four tools plus `to_tool_error()` mapping of domain exceptions. |
| `mcp_server/stdio.py` | Fallback entry point: same tools, token from `HUNTFLOW_TOKEN`, verified on every call. |
| `TokenService` | `issue(db, user_id, label)` returns the secret once; `verify(db, secret)` hashes (SHA-256) and looks up an unrevoked row, writing nothing; `revoke(db, user_id, token_id)`; `list_tokens(db, user_id)` returns metadata without secrets. Multiple active tokens per user (DEC-07). |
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
- Read tools open a read-only session scope that never commits (MCP-02.6). Token verification is a pure lookup with no `last_used_at` update, so authenticating a read call writes nothing either. `add_application` calls only `create` (MCP-02.7).
- The `add_application` description states: "Creates a new application. Show the user the exact company, role and other details and get their approval before calling." (MCP-02.8).
- Tool results are JSON data with fixed keys. No free-text instructions are appended (MCP-02.9).
## Data models

Table `mcp_tokens` (overview §4): `id`, `user_id`, `token_hash` (unique), `label`, `created_at`, `revoked_at`. No secret and no usage timestamp are stored.

## Error handling

- Authentication: missing, malformed, wrong or revoked token → HTTP 401 from the verifier, with no body detail and no tool execution.
- Validation → `ToolError("Invalid <argument>: <reason>")` (MCP-02.3).
- Duplicate → `ToolError("You already track <role> at <company>.")` (MCP-06.3).
- Anything else → `ToolError("Something went wrong. Try again.")`, with the detail only in a redacted server log (MCP-NFR-01.2).

## Client configuration

The committed `.kiro/settings/mcp.json` (shown in full in overview §8) points Kiro at `http://localhost:8000/mcp` with the header `Authorization: Bearer ${HUNTFLOW_TOKEN}` and `autoApprove` listing only the three read tools. It holds no secret: each user exports `HUNTFLOW_TOKEN` and approves it under Kiro's **Mcp Approved Env Vars** setting.

`add_application` is absent from `autoApprove`, and a Kiro permission rule with effect `ask` for `huntflow/add_application` keeps the prompt even in "Approve for me" or trust-all modes. The README documents both, and the demo runs in Supervised mode. The DEC-14 check (call it, see the prompt, decline once, confirm no call reached the server) is recorded in `docs/verification/mcp-approval.md` with the Kiro version and mode, after it is performed in T-20.

## Why a custom server, not an existing one

The workflow is private tracker data owned by HuntFlow; no existing MCP server exposes it. The interface is deliberately small (four tools) so the approval surface and test surface stay small. Gmail access (Wave 3) uses an existing third-party server instead, because inventing a mail connector is out of scope and credentials must stay outside HuntFlow.

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| MCP-01.1–01.6 | `TokenService`, token settings page, one-time display, per-token revoke |
| MCP-02.1–02.9 | `HuntFlowTokenVerifier`, fixed tool registry, read-only scope, description text, data-only results, `ask` rule and `autoApprove` list |
| MCP-03–06 | tool table above and DEC-06 bounds in schemas |
| MCP-NFR-01.1–01.3 | hash-only storage, shared redacted error mapping, `user_id` from the token |

## Correctness properties

1. No tool body runs for a request without a valid, unrevoked token (MCP-02.2).
2. After any sequence of read-tool calls, the rows of every table are unchanged, `mcp_tokens` included (MCP-02.6).
3. The tool registry is exactly the Wave 1 set (MCP-02.5).

## Testing strategy

Contract tests per tool: valid call, each invalid argument, empty result, ordering ties. Negative tests: missing, malformed, wrong and revoked token (expect 401, no tool executed); token of user A cannot see user B's applications; registry equals the four names; read tools leave a full table snapshot unchanged; unsafe `portal_url` rejected; a foreign `Origin` is rejected. Tests use FastMCP's in-process client or `StreamingASGITransport`, because the plain ASGI transport cannot complete a streaming response. A config test asserts that `.kiro/settings/mcp.json` auto-approves read tools only and contains no literal token.
