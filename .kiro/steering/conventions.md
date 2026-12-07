---
inclusion: always
---

# HuntFlow — Development Conventions

## Code and design

Use snake_case for Python modules, functions, and variables, PascalCase for classes, and test_ for test modules. Keep business rules in services. HTTP handlers and MCP tools validate input and delegate to services. For example, both manual creation and tracking a discovered posting should invoke the same duplicate check.

Treat expected validation and conflict errors consistently at interface boundaries. Keep internal error details and personal data out of user-facing errors and logs. Define the API representation and framework-specific conventions when the stack is confirmed.

## Tests and workflow

Use synthetic or legally shareable samples for postings and email. Run tests and the demo without live dependencies. Test domain rules directly and cover normal interface paths, validation errors, and rejected actions. Coverage targets and tooling are open.

Use Kiro specs for feature work. Record EARS requirements and acceptance criteria, then trace requirement IDs through design, tasks, and tests. Plan a reusable Skill that turns a business rule into an EARS requirement, acceptance criteria, and a test skeleton. Plan Kiro hooks for tests, linting, and traceability updates. Confirm hook triggers and tooling during setup. Track work in Jira and coordinate in Discord.
