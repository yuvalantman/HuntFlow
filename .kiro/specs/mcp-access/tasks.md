# Implementation Plan — MCP Access

Task IDs match [task-plan.md](../../../docs/design/task-plan.md). Requires accounts T-12. Run T-20 first: it settles risk R-01 before the other tools are built.

- [ ] 1. T-20 MCP spike
  - FastMCP 2.x (`fastmcp`) mounted with `mcp.http_app(path="/")` at `/mcp`, MCP lifespan combined with the app lifespan; one read tool
  - Try `HuntFlowTokenVerifier` carrying `user_id` in the `AccessToken` claims; if that fails, switch to the `get_http_headers(include={"authorization"})` fallback (design §6.1)
  - Connect Kiro using `.kiro/settings/mcp.json` with `${HUNTFLOW_TOKEN}` (approved under Mcp Approved Env Vars); record what `Origin` Kiro sends
  - Add the Kiro `ask` rule for `huntflow/add_application`; in Supervised mode and in "Approve for me" mode, confirm the prompt appears, decline once and confirm no call reached the server
  - Record Kiro version, mode, rule file and results in `docs/verification/mcp-approval.md`
  - _Requirements: MCP-02.8, DEC-14, risk R-01_

- [ ] 2. T-21 `TokenService` and token settings page
  - Issue (`hf_` + 32 random bytes, shown once), list without secrets, revoke; `verify` writes nothing
  - _Requirements: MCP-01.1–01.6, MCP-NFR-01.1_

- [ ] 3. T-22 Token verifier, Origin guard, error mapping, registry test
  - Missing, malformed, wrong and revoked tokens return 401 and run no tool; foreign `Origin` rejected
  - Registry equals the four Wave 1 names
  - _Requirements: MCP-02.1–02.5, MCP-NFR-01.2_

- [ ] 4. T-23 Tools `list_applications`, `list_stalled`, `list_upcoming`, `add_application`
  - Shared schemas and services; `add_application` description carries the approval text; results are data only
  - Contract tests per tool; read tools leave every table's rows unchanged
  - _Requirements: MCP-02.6–02.9, MCP-03.1–03.5, MCP-04.1–04.5, MCP-05.1–05.5, MCP-06.1–06.4_

- [ ] 5. T-29 README and committed Kiro configuration
  - Setup and run steps, each tool's purpose, arguments and returned fields, `.kiro/settings/mcp.json` (read tools only in `autoApprove`, no literal token), the `ask` rule, Supervised mode for the demo, known issues
  - Config test: `autoApprove` holds read tools only and the file contains no token
  - _Requirements: MCP-02 client-approval paragraph, testing.md (MCP configuration)_
