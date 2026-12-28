"""Tests for the Skill's own scripts.

Run from the repository root:
  uv run --no-project --with pytest pytest .kiro/skills/ears-to-pytest/tests
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_traceability
import extract_criteria
from spec_reader import expand_references, load_requirements, load_tasks

REQUIREMENTS = """# Requirements Document
## Requirements
### Requirement 1 — Lights (LMP-01)

Uses [DEC-02](../../../docs/decisions.md#dec-02).

| From | To |
| --- | --- |
| Off | On |

#### Acceptance Criteria

1. (LMP-01.1) WHEN the switch is pressed, THE Lamp SHALL turn on.
2. (LMP-01.2) IF the bulb is broken, THEN THE Lamp SHALL report a fault.
3. (LMP-01.3) THE Lamp SHALL use one bulb.

## Non-Functional Requirements

### Safety (LMP-NFR-01)

1. (LMP-NFR-01.1) THE Lamp SHALL stay below 40 degrees.
"""
TASKS = """# Plan
- [{switch}] 1. T-01 Switch
  - _Requirements: LMP-01.1–01.2, DEC-02_
- [ ] 2. T-02 Bulb
  - _Requirements: LMP-01.2, LMP-01.3, LMP-NFR-01_
"""


@pytest.fixture
def repo(tmp_path):
    spec = tmp_path / "specs" / "lamp"
    spec.mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (spec / "requirements.md").write_text(REQUIREMENTS, encoding="utf-8")
    (spec / "tasks.md").write_text(TASKS.format(switch=" "), encoding="utf-8")
    return tmp_path


def check(repo, *extra):
    return check_traceability.main(
        ["--specs", str(repo / "specs"), "--tests", str(repo / "tests"), *extra]
    )


def add_test(repo, body):
    (repo / "tests" / "test_lamp.py").write_text(body, encoding="utf-8")


def test_reads_criteria_word_for_word(repo):
    requirement = load_requirements(repo / "specs")["LMP-01"]
    assert [c.id for c in requirement.criteria] == ["LMP-01.1", "LMP-01.2", "LMP-01.3"]
    assert (
        requirement.criteria[0].text
        == "WHEN the switch is pressed, THE Lamp SHALL turn on."
    )
    assert "| Off | On |" in requirement.section
    assert "LMP-NFR-01" not in requirement.section


@pytest.mark.parametrize(
    ("text", "known", "unknown"),
    [
        ("LMP-01.1–01.3", {"LMP-01.1", "LMP-01.2", "LMP-01.3"}, set()),
        ("LMP-01.1-LMP-01.2", {"LMP-01.1", "LMP-01.2"}, set()),
        ("LMP-NFR-01", {"LMP-NFR-01.1"}, set()),
        ("LMP-01.9, LMP-07", set(), {"LMP-01.9", "LMP-07"}),
        ("DEC-02, T-20", set(), set()),
    ],
)
def test_expands_references(repo, text, known, unknown):
    assert expand_references(text, load_requirements(repo / "specs")) == (
        known,
        unknown,
    )


def test_duplicate_requirement_is_refused(repo):
    other = repo / "specs" / "other"
    other.mkdir()
    (other / "requirements.md").write_text(REQUIREMENTS, encoding="utf-8")
    with pytest.raises(ValueError, match="LMP-01 is defined twice"):
        load_requirements(repo / "specs")


def test_extract_prints_criteria_and_tasks(repo, capsys):
    assert extract_criteria.main(["lmp-01", "--specs", str(repo / "specs")]) == 0
    output = capsys.readouterr().out
    assert "IF the bulb is broken, THEN THE Lamp SHALL report a fault." in output
    assert "- LMP-01.2: T-01, T-02" in output


@pytest.mark.parametrize("wanted", ["LMP-99", "LMP-01.9", "nonsense"])
def test_extract_refuses_unknown_ids(repo, capsys, wanted):
    assert extract_criteria.main([wanted, "--specs", str(repo / "specs")]) == 2
    assert "is not defined" in capsys.readouterr().err


def test_no_tests_yet_is_pending_not_a_problem(repo, capsys):
    assert check(repo) == 0
    assert (
        "0 tested, 0 partial, 4 pending, 0 no task, 0 problems"
        in capsys.readouterr().out
    )


def test_tested_and_partial_are_reported_separately(repo, capsys):
    add_test(
        repo,
        'def test_on():\n    """LMP-01.1: on. LMP-01.2 (partial): rule only."""\n    assert 1 + 1 == 2\n',
    )
    assert check(repo) == 0
    output = capsys.readouterr().out
    assert "| LMP-01.1 | tested | T-01 | `test_on` |" in output
    assert "| LMP-01.2 | partial | T-01, T-02 | `test_on` |" in output


@pytest.mark.parametrize(
    ("body", "problem"),
    [
        (
            'def test_a():\n    """LMP-01.8: invented."""\n    assert f()\n',
            "LMP-01.8 does not exist",
        ),
        (
            'def test_a():\n    """Turns on."""\n    assert f()\n',
            "names no requirement ID",
        ),
        ('def test_a():\n    """LMP-01: all of it."""\n    assert f()\n', "too broad"),
        ('def test_a():\n    """LMP-01.1: on."""\n    f()\n', "checks nothing"),
        ('def test_a():\n    """LMP-01.1: on."""\n    assert True\n', "checks nothing"),
        ("def test_a(:\n", "does not parse"),
    ],
)
def test_bad_tests_are_problems(repo, capsys, body, problem):
    add_test(repo, body)
    assert check(repo) == 1
    assert problem in capsys.readouterr().err


@pytest.mark.parametrize(
    "body",
    [
        'import pytest\n\n@pytest.mark.skip(reason="later")\ndef test_a():\n    """LMP-01.1: on."""\n    assert f()\n',
        'import pytest\n\ndef test_a():\n    """LMP-01.1: on."""\n    pytest.skip("later")\n',
    ],
)
def test_skipped_test_never_counts_as_tested(repo, capsys, body):
    add_test(repo, body)
    assert check(repo) == 0
    assert "| LMP-01.1 | pending |" in capsys.readouterr().out


def test_steering_rule_is_accepted_only_if_the_file_exists(repo, capsys):
    steering = repo / "steering"
    steering.mkdir()
    (steering / "conventions.md").write_text("# Rules", encoding="utf-8")
    add_test(
        repo,
        'def test_layers():\n    """conventions.md (layers): no web imports."""\n    assert f()\n',
    )
    assert check(repo, "--steering", str(steering)) == 0
    add_test(
        repo,
        'def test_layers():\n    """made-up.md: no web imports."""\n    assert f()\n',
    )
    assert check(repo, "--steering", str(steering)) == 1
    assert "names no requirement ID" in capsys.readouterr().err


def test_done_task_without_a_test_is_a_problem(repo, capsys):
    (repo / "specs" / "lamp" / "tasks.md").write_text(
        TASKS.format(switch="x"), encoding="utf-8"
    )
    assert check(repo) == 1
    errors = capsys.readouterr().err
    assert "LMP-01.1: T-01 done, but no complete test names it" in errors
    assert "LMP-01.2" not in errors  # T-02 also cites it and is still open


def test_uncovered_and_unknown_task_references_are_problems(repo, capsys):
    (repo / "specs" / "lamp" / "tasks.md").write_text(
        "- [ ] 1. T-01 Switch\n  - _Requirements: LMP-01, LMP-05.1_\n", encoding="utf-8"
    )
    assert check(repo) == 1
    errors = capsys.readouterr().err
    assert "LMP-NFR-01.1: no task covers this criterion" in errors
    assert "T-01 cites LMP-05.1, which does not exist" in errors


def test_write_creates_the_report(repo):
    target = repo / "docs" / "traceability.md"
    assert check(repo, "--write", str(target)) == 0
    assert "| LMP-01.1 | pending | T-01 | — |" in target.read_text(encoding="utf-8")


def test_missing_specs_folder_is_an_error(repo, capsys):
    assert check_traceability.main(["--specs", str(repo / "nowhere")]) == 2
    assert "No requirements found" in capsys.readouterr().err


def test_tasks_know_whether_they_are_done(repo):
    (repo / "specs" / "lamp" / "tasks.md").write_text(
        TASKS.format(switch="x"), encoding="utf-8"
    )
    tasks = load_tasks(repo / "specs", load_requirements(repo / "specs"))
    assert [(t.label, t.done) for t in tasks] == [("T-01", True), ("T-02", False)]
