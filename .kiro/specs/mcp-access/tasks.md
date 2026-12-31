# Implementation Plan — MCP Access

Task IDs match [task-plan.md](../../../docs/design/task-plan.md). Requires accounts T-12 and T-15, and tracker T-17. T-21 comes first because T-20 needs a real token; T-20 settles risk R-01 before the other tools are built.

- [ ] 1. T-21 `TokenService` and token settings page
  - Issue (`hf_` + 32 random bytes, shown once), list without secrets, revoke; `verify` writes nothing
  - The secret appears only in the response that creates it: never in a URL, redirect, log or later page
  - _Requirements: MCP-01.1–01.6, MCP-NFR-01.1_

- [ ] 2. T-20 MCP spike
  - Add `fastmcp>=2.14,<3`. The design is written for 2.x and newer major versions exist, so do not install the latest
  - Mount it with `mcp.http_app(path="/")` at `/mcp`, MCP lifespan combined with the app lifespan; one read tool, `list_applications`
  - `HuntFlowTokenVerifier` carries `user_id` in the `AccessToken` claims. Use the `get_http_headers(include={"authorization"})` fallback (design §6.1) only if that fails
  - Create `.kiro/settings/mcp.json` with `${HUNTFLOW_TOKEN}` and never a real token
  - By hand (team): approve the variable under Mcp Approved Env Vars, connect Kiro and list applications. Check that Kiro still sends the token after the redirect from `/mcp` to `/mcp/`; if it does not, use `/mcp/` in the configuration. Record the Kiro version, the `Origin` it sends and the result in `docs/verification/mcp-approval.md`
  - _Requirements: MCP-02.2, risk R-01_

- [ ] 3. T-22 Token verifier, Origin guard, error mapping
  - Missing, malformed, wrong and revoked tokens return 401 and run no tool; foreign `Origin` rejected
  - _Requirements: MCP-02.1–02.4, MCP-NFR-01.2_

- [ ] 4. T-23 Tools `list_applications`, `list_stalled`, `list_upcoming`, `add_application`
  - Run `/ears-to-pytest MCP-06` before starting this task
  - Shared schemas and services; `add_application` description carries the approval text; results are data only
  - Registry test: the tool names equal the four Wave 1 names
  - Contract tests per tool; read tools leave every table's rows unchanged
  - By hand (team): add the Kiro `ask` rule for `huntflow/add_application`. In Supervised mode and in "Approve for me" mode, confirm the prompt appears, decline once and confirm no call reached the server. Record it in `docs/verification/mcp-approval.md`
  - _Requirements: DEC-14, MCP-02.5–02.9, MCP-03.1–03.5, MCP-04.1–04.5, MCP-05.1–05.5, MCP-06.1–06.4_

- [ ] 5. T-29 README and committed Kiro configuration
  - Setup and run steps, each tool's purpose, arguments and returned fields, `.kiro/settings/mcp.json` (read tools only in `autoApprove`, no literal token), the `ask` rule, Supervised mode for the demo, known issues
  - Config test: `autoApprove` holds read tools only and the file contains no token
  - _Requirements: MCP-02 client-approval paragraph, testing.md (MCP configuration)_
