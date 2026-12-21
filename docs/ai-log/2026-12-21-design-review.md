# AI log — Design review and corrections (21 December 2026)

**What was done** · A second Claude session (Claude Code) reviewed the 20 December design draft against the course guidelines and slides (design.md structure, class diagrams, wireframes, spec context), the steering documents, requirements baseline 1.0 and the current documentation of Kiro, FastMCP and pwdlib. The team approved the recommendations and all fixes, which were then applied on the design branch. No code exists yet; the remaining technical claims are tested in task T-20.

## Team decisions (21 Dec 2026)

| Item | Decision | Reason |
| --- | --- | --- |
| D-03 CSRF token plus Origin check | Keep | `SameSite=Lax` treats every `localhost` port as the same site, so it alone does not meet ACC-NFR-01.6 |
| Login throttling | Drop for the local beta; risk R-12 for any hosted deployment | Not in the requirements; loopback-only server; would add an untested 429 path |
| 14-day session lifetime | Keep, recorded as D-16 | Sessions need an end; no requirement conflicts |
| D-06 reminder as a column | Keep | DEC-04 approves one active reminder per application |

## Errors found in the AI draft and how they were corrected

| # | Error in the draft | Correction |
| --- | --- | --- |
| 1 | `mcp_tokens.last_used_at` made every read-tool call write a row, contradicting MCP-02.6 and the draft's own "read-only scope" | Column removed; verification is a pure lookup |
| 2 | Two different Kiro config locations and token placeholders (overview vs. mcp-access design) | One committed `.kiro/settings/mcp.json` using `${HUNTFLOW_TOKEN}`, an approved Kiro env var |
| 3 | Assumed `autoApprove` guarantees a prompt for create tools; Kiro's "Approve for me" and trust-all modes can run unlisted tools | Kiro `ask` rule for every create tool, Supervised mode for the demo, R-01 and the DEC-14 check updated |
| 4 | Auth wrapper "reads `Authorization`", but FastMCP's `get_http_headers()` strips that header by default | `TokenVerifier` subclass (D-17) rejects with 401 before any tool runs; explicit `include={"authorization"}` as fallback |
| 5 | FastMCP mount omitted the required lifespan and would have served `/mcp/mcp` | `http_app(path="/")` mounted at `/mcp`, MCP lifespan combined with the app lifespan; package pinned as standalone `fastmcp` 2.x |
| 6 | Status colours delegated to the dashboard design by `ui.md` were never defined | Six status tokens derived for the approved palette, with contrast checked (D-18) |
| 7 | `HUNTFLOW_SECRET_KEY` had no consumer and contradicted D-04 | Removed |
| 8 | Class diagram had no types, visibility or multiplicities; services and exceptions missing | Typed UML class diagram with stereotypes, exceptions and all Wave 1 services |
| 9 | No screens or wireframes, although the course design structure includes UI design | Page map and dashboard wireframe added to the dashboard design |
| 10 | Spec designs relied on a link to the overview, but Kiro does not load other documents automatically | `design-context` steering file includes the overview; spec designs use the standard sections |
| 11 | Dashboard claimed "one query" while calling services that query again | Pure `classify` and `stalled_among` functions shared by dashboard and MCP |
| 12 | Smaller inconsistencies: initial status attributed to `TransitionRules`, migrations run twice, notes limit unstated, middleware order unspecified, MCP arrow bypassing the host check | Each corrected in the overview |

## Claims verified against documentation

- Kiro: workspace config at `.kiro/settings/mcp.json`; remote servers take `url` and `headers`; `${VAR}` expansion only for approved variables; `autoApprove` and `disabledTools`; permission precedence deny > ask > allow > classifier. Streamable HTTP is not named explicitly in Kiro's docs, so T-20 tests it.
- FastMCP: mounting and lifespan requirements, `get_http_headers` exclusions, `get_access_token`, `TokenVerifier`.
- pwdlib: `PasswordHash.recommended()` uses argon2; `hash`, `verify` and `verify_and_update` exist.

## Still to verify in T-20

Whether the `AccessToken` claims can carry `user_id`; what `Origin` Kiro sends; that the `ask` rule prompts in "Approve for me" mode on the Kiro version used for the demo.
