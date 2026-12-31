"""conventions.md (workflow): the edit hook picks the right files and tests."""

import io
import json
from pathlib import Path

import pytest

from scripts import check_edited_file
from scripts.check_edited_file import ROOT, edited_path, related_tests


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A small project whose tests import modules in different ways."""
    tests = tmp_path / "tests" / "unit"
    tests.mkdir(parents=True)
    files = {
        "test_direct.py": "from app.services.dates import classify\n",
        "test_package.py": "from app.services import (\n    dates,\n    stalled,\n)\n",
        "test_other.py": "from app.services.dates_extra import x\n# services.dates\n",
    }
    for name, text in files.items():
        (tests / name).write_text(text, encoding="utf-8")
    return tmp_path


def test_module_selects_only_tests_that_import_it(project):
    """conventions.md (workflow): related tests are those importing the module."""
    found = related_tests(Path("app/services/dates.py"), project)
    assert [path.name for path in found] == ["test_direct.py", "test_package.py"]


def test_module_without_tests_selects_none(project):
    """conventions.md (workflow): a module no test imports has no related tests."""
    assert related_tests(Path("app/main.py"), project) == []


def test_edited_test_file_selects_itself(project):
    """conventions.md (workflow): an edited test file is run itself."""
    path = Path("tests/unit/test_direct.py")
    assert related_tests(path, project) == [path]


@pytest.mark.parametrize("prefix", ["", f"{ROOT}/"])
def test_path_is_read_from_the_kiro_event(prefix):
    """conventions.md (workflow): relative and absolute event paths both work."""
    event = json.dumps({"tool_input": {"path": f"{prefix}app/config.py"}})
    assert edited_path(event) == Path("app/config.py")


@pytest.mark.parametrize(
    "file_path",
    [
        "",
        "README.md",
        "app/missing.py",
        "../outside.py",
        "scripts/check_edited_file.py",
    ],
)
def test_other_files_are_ignored(file_path):
    """conventions.md (workflow): files outside the checked folders are skipped."""
    assert edited_path(json.dumps({"tool_input": {"path": file_path}})) is None


def test_event_without_a_path_is_ignored():
    """conventions.md (workflow): a tool call that names no file is skipped."""
    assert edited_path('{"tool_name": "fs_write"}') is None


def test_failure_is_reported_in_the_format_kiro_reads(monkeypatch, capsys):
    """conventions.md (workflow): a ruff failure reaches the agent as feedback."""
    event = json.dumps({"tool_input": {"path": "app/config.py"}})
    monkeypatch.setattr("sys.stdin", io.StringIO(event))
    monkeypatch.setattr(check_edited_file, "related_tests", lambda path: [])
    monkeypatch.setattr(check_edited_file, "run", lambda *command: (1, "F401 unused"))
    assert check_edited_file.main() == 0
    feedback = json.loads(capsys.readouterr().out)
    assert feedback["decision"] == "block"
    assert "F401 unused" in feedback["reason"]


def test_clean_file_reports_nothing(monkeypatch, capsys):
    """conventions.md (workflow): no feedback when every check passes."""
    event = json.dumps({"tool_input": {"path": "app/config.py"}})
    monkeypatch.setattr("sys.stdin", io.StringIO(event))
    monkeypatch.setattr(check_edited_file, "run", lambda *command: (0, ""))
    assert check_edited_file.main() == 0
    assert capsys.readouterr().out == ""
