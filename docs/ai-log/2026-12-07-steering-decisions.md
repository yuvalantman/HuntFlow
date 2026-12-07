# Steering revision decisions — 2026-12-07

Claude Code session (Kiro workspace). Claude reviewed the first steering draft against the final proposal and the course guidelines, explained the system, proposed changes, and applied them only after Yuval approved each list. Context: `2026-12-07-handoff.md`.

## Decisions (human-approved)

| Decision | Reason |
| --- | --- |
| Per-user accounts (email + password, argon2, server-side session) | Each job seeker's data must stay separate. Accounts are not "multi-user collaboration", which stays out of scope. |
| No in-app chat; AI only through the user's own MCP assistant | Keeps HuntFlow free of LLM keys and cost; matches the proposal's agent model. |
| MCP tools grow from one to seven across waves (`tech.md`) | Yuval asked for useful tools such as adding an application from the assistant. Kept small because the guidelines reward a disciplined scope over tool count. |
| MCP may read and create, never edit, delete or change status | Emails and postings are untrusted and could mislead an assistant (prompt injection); the worst case becomes an extra, deletable record. |
| Gmail read by the assistant only when the user asks; HuntFlow never connects to Gmail | Yuval first assumed a daily HuntFlow-run Gmail scan; that would need stored Gmail credentials, which the proposal excludes. |
| Optional `portal_url` field; no portal credentials, no auto-login | Yuval asked about storing candidate-portal logins. Rejected: reversible password storage is a breach risk and automated logins usually break portal terms. |
| Local beta; claude.ai/ChatGPT connectors out of scope | Guidelines require reviewers to run the system from instructions without inaccessible dependencies; web connectors would need public HTTPS and OAuth. |
| Concrete stack: Python 3.12, FastAPI, Jinja2 + HTMX, SQLite + SQLAlchemy + Alembic, FastMCP, uv, pytest, ruff | The proposal promised the stack would be confirmed in steering. |
| Account deletion added; data export removed | Deletion supports privacy; export was never promised in the proposal. |
| Palette `#DDE3E8` / `#3A0F34` / `#EAAA00` with usage rules | Yuval's colours. Contrast check showed gold fails on the light background (1.6:1) and with white text (2.1:1), so `ui.md` restricts the accent to plum surfaces or plum text. |

## Corrections to the first AI-generated steering draft

- Diagrams linked with markdown links, which Kiro does not load → `#[[file:...]]` in `diagrams.md`.
- Six `always` files + one `manual` → `always` core, `fileMatch` for testing, UI and integrations, `auto` for diagrams.
- Gmail rules repeated in three files → one source (`integrations.md`), hard rules in `constraints.md`.
- Stack, ORM, coverage and hooks left "open" → decided.
- Missing dependency policy, UI/UX conventions and code example → added.
- Use case diagram: invalid actor-to-actor association `AI -- Gmail` removed; "Check Duplicate" include and account use cases added.
- Deployment diagram: `<<device>>` stereotypes, MCP authentication and local placement shown.
- Claude added an unrequested branch/commit-message rule while applying the changes; it was removed before review because it had not been approved.

## Peer review of the submission zip (Codex, run by a teammate)

| Finding | Verdict | Action |
| --- | --- | --- |
| `#[[file:...]]` paths in `diagrams.md` should be `../../diagrams/...` | Rejected. Kiro docs: workspace steering paths "resolve from the workspace root". The suggested paths would point outside the project. | None. |
| Wave 1 exceeds the proposal (accounts, extra MCP tools) without saying so; MCP creates lack user approval | Accepted. The earlier draft had also dropped the old rule that MCP writes need user approval. | `product.md` records the scope change; `constraints.md`, `tech.md` and `testing.md` require client approval for create tools (read tools only may be auto-approved). |
| "Manage Applications" `<<include>>` Check Duplicate implies the check on view and delete | Accepted. | Split into Add (shared by Job Seeker and AI), Edit and View/Delete; only Add, Edit and Track a Posting include Check Duplicate. |
