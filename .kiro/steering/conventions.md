---
inclusion: always
---

# HuntFlow — Development Conventions

## Code

- `snake_case` for modules, functions and variables; `PascalCase` for classes; `UPPER_SNAKE_CASE` for constants. Type hints on all public functions.
- Layers: routers and MCP tools validate input and delegate; services own every business rule; models only persist. A rule implemented twice is a defect.
- Services take the current `user_id` explicitly and filter every query by it.
- Services raise domain exceptions (`NotFoundError`, `DuplicateApplicationError`, `InvalidTransitionError`, `ValidationError`). Routers map them to 404 / 409 / 422 with a plain message; MCP tools map them to a short tool error. Never expose stack traces or other users' data.
- ruff must pass with no warnings before commit.

```python
# app/routers/applications.py — validate, delegate, render
@router.post("/applications")
def create(form: ApplicationCreate = Depends(ApplicationCreate.as_form),
           user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        app = applications.create(db, user.id, form)
    except DuplicateApplicationError as e:
        return render_form_error(form, str(e), status_code=409)
    return redirect_to(app)

# mcp_server/tools.py — same schema, same service, same rule
@mcp.tool()
def add_application(args: ApplicationCreate, ctx: Context) -> ApplicationOut:
    user_id = authenticate(ctx)
    return applications.create(get_session(), user_id, args)
```

## Workflow

- Feature work goes through a Kiro spec: EARS requirements with IDs (e.g. `TRK-03`), acceptance criteria, design and tasks. Each test names the criterion ID it verifies (e.g. `TRK-03.1`); write tests with the `ears-to-pytest` Skill. Steering holds only cross-cutting rules; feature details belong in specs.
- Hooks: after each agent edit in `app/`, `mcp_server/` or `tests/`, `check-after-edit` runs `ruff check` and the related tests; after each spec task, `traceability-after-task` refreshes `docs/verification/traceability.md`.
- Before finishing a spec task, run `uv run ruff format app mcp_server migrations scripts tests`, `uv run pytest`, `uv run ruff check` and `uv run python .kiro/skills/ears-to-pytest/scripts/check_traceability.py`, and report the real results and every problem listed.
- Tasks and defects live in Jira; team discussion and shared documents in Discord.
- Review all AI output before accepting it; record significant decisions and rejected proposals in `docs/ai-log/`.
