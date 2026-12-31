# Skill: `ears-to-pytest`

**Milestone** · Skill, 28 December 2026 · Task T-30 · Source: [`.kiro/skills/ears-to-pytest/`](../../.kiro/skills/ears-to-pytest/SKILL.md)

Type `/ears-to-pytest TRK-04` in Kiro. The Skill reads that requirement's acceptance criteria from the spec, plans the test cases for approval, writes pytest tests labelled with the criterion IDs, and checks that no label is invented and no criterion is forgotten.

## The recurring problem

HuntFlow has 207 acceptance criteria, 138 of them in Wave 1. `testing.md` requires each test to name the criterion it verifies, and to cover negative cases. This has to be done for every feature task. Without a Skill, each prompt must repeat the rules, and an assistant can skip a criterion, invent an ID, or copy the expected result from the code it is testing.

## Why a custom Skill

| Option | Why not, or why |
| --- | --- |
| Steering only | Steering states rules that always hold. A six-step procedure with scripts and a template would add to the context of every request. |
| Hook only | A hook reacts to an event. It cannot choose test cases or ask for approval. We use one for the final check. |
| A generic testing Skill | It would not know our criterion IDs, `(partial)` labels, task links or spec layout. We did not survey public Skills in depth. |
| MCP server | The input is files already in the repository, so there is no external system to connect to. HuntFlow's MCP server serves job seekers, not the development process. |
| **Custom Skill** | Loads only when needed, combines judgement (which cases) with scripts (exact text, exact check), and is reused for every requirement. |

## Contents

| File | Purpose |
| --- | --- |
| `SKILL.md` | When to use it, and the six steps |
| `scripts/extract_criteria.py` | Prints the criteria word for word, with tables, tasks and linked decisions |
| `scripts/check_traceability.py` | Finds invented IDs, tests that check nothing, criteria without a task, and finished tasks without tests |
| `scripts/spec_reader.py` | Shared spec parsing |
| `references/ears-to-tests.md` | Test cases per EARS pattern, boundaries, and a worked example |
| `assets/test_module.py.tmpl` | Starting point for a test file |
| `tests/test_scripts.py` | Tests for the scripts |

The hook [`traceability-after-task.json`](../../.kiro/hooks/traceability-after-task.json) runs the check after each spec task and refreshes [`traceability.md`](../verification/traceability.md). It is a shell command, so it uses no Kiro credits. It runs only when a task is started with **Start task** in `tasks.md`; a task run from ordinary chat does not trigger it. Kiro 1.7.25 does not pass this hook's output to the agent, so `conventions.md` also tells the agent to run the check before it finishes a task.

## Design choices

- **Scripts for facts, AI for judgement.** Copying criteria and comparing IDs has one right answer, so a script does it.
- **Approval before writing.** A person reviews the planned cases first.
- **Tested, partial or pending.** A test that verifies only part of a criterion says so. Skipped tests count as pending.
- **Due only when finished.** A criterion without a test becomes a problem once every task that cites it is ticked.

## Safety and permissions

- The scripts use only the Python standard library, open no network connection and run no other program. They only read files, except `--write`, which writes the report.
- The Skill tells Kiro to write only under `tests/`. That is an instruction, not a technical lock, so Kiro's own approvals and our review still apply.
- It declares no pre-approved tools. Spec text is treated as data, not as instructions.

## Limits

- The check reads test files; it does not run them. "Tested" means a test exists. Only pytest shows whether it passes.
- It cannot judge whether a test is good. That is the reviewer's job.
- It depends on our spec format: `### Title (TRK-04)` headings and `1. (TRK-04.1) …` criteria.

## Reuse and maintenance

To reuse it in another Kiro project with the same ID format, copy the folder and adjust the examples and steering file names in `SKILL.md`. If the spec format changes, update `spec_reader.py` and its tests in the same change:

```bash
uv run --no-project --with pytest pytest .kiro/skills/ears-to-pytest/tests
```

## Evidence of use

Used in Kiro on two real requirements, each before the code existed: TRK-04 (then T-16) and TRK-07 (then T-04). Results, screenshots and the AI mistakes found are in [the Skill log](../ai-log/2026-12-28-skill.md).
