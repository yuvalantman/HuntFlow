# HuntFlow

A web application where job seekers track their applications, with an MCP server for their own AI assistant. In development: only the project skeleton, status rules and input validators exist so far.

## Skill milestone (28 December 2026)

- Skill: [`.kiro/skills/ears-to-pytest/SKILL.md`](.kiro/skills/ears-to-pytest/SKILL.md)
- Rationale: [`docs/skill/ears-to-pytest.md`](docs/skill/ears-to-pytest.md)
- Evidence of use: [`docs/ai-log/2026-12-28-skill.md`](docs/ai-log/2026-12-28-skill.md)

## Run the checks

Needs [uv](https://docs.astral.sh/uv/), which installs Python 3.12 if it is missing. From this folder:

```bash
uv run pytest
uv run python .kiro/skills/ears-to-pytest/scripts/check_traceability.py
uv run pytest .kiro/skills/ears-to-pytest/tests
```

To use the Skill, open this folder in Kiro and type `/ears-to-pytest TRK-04` in chat.
