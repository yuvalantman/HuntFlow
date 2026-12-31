"""Kiro hook: after the agent edits a Python file, run ruff and the related tests.

Kiro sends the PostToolUse event as JSON on stdin, with the file in
`tool_input.path`. If something fails, this prints one JSON object that Kiro
passes to the agent as feedback. The edit itself is never undone.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKED = ("app", "mcp_server", "tests")
MAX_LINES = 40
NOTE = (
    "Expected while a change is unfinished or a test is written before its code. "
    "Otherwise fix the code; never weaken a test to make it pass."
)


def related_tests(path: Path, root: Path = ROOT) -> list[Path]:
    """Return the test files for `path` (relative to `root`).

    A test file is related to itself. A module is related to the tests that
    import it directly; indirect use is left to the full run after the task.
    """
    if path.parts[0] == "tests":
        return [path] if path.name.startswith("test_") else []
    parts = list(path.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    module, name = ".".join(parts), parts[-1]
    patterns = [rf"^\s*(from|import)\s+{re.escape(module)}\b"]
    if len(parts) > 1:
        parent = re.escape(".".join(parts[:-1]))
        patterns.append(rf"^\s*from\s+{parent}\s+import\s[^\n]*\b{re.escape(name)}\b")
        patterns.append(rf"^\s*from\s+{parent}\s+import\s*\([^)]*\b{re.escape(name)}\b")
    imports = re.compile("|".join(patterns), re.MULTILINE)
    return [
        test.relative_to(root)
        for test in sorted((root / "tests").rglob("test_*.py"))
        if imports.search(test.read_text(encoding="utf-8"))
    ]


def edited_path(event: str) -> Path | None:
    """Return the edited file relative to the project, or None if not checked."""
    raw = json.loads(event).get("tool_input", {}).get("path")
    if not raw:
        return None
    path = (ROOT / raw).resolve()
    if path.suffix != ".py" or not path.is_file() or not path.is_relative_to(ROOT):
        return None
    path = path.relative_to(ROOT)
    return path if path.parts[0] in CHECKED else None


def run(*command: str) -> tuple[int, str]:
    """Run a Python module in the project and return its exit code and output."""
    result = subprocess.run(
        [sys.executable, "-m", *command], cwd=ROOT, capture_output=True, text=True
    )
    return result.returncode, (result.stdout + result.stderr).strip()


def main() -> int:
    """Check the edited file and report problems to the agent."""
    path = edited_path(sys.stdin.read())
    if path is None:
        return 0
    problems = []
    code, output = run("ruff", "check", "--output-format=concise", str(path))
    if code:
        problems.append(f"ruff check {path}:\n{output}")
    tests = [str(test) for test in related_tests(path)]
    if tests:
        code, output = run("pytest", "-q", "--tb=short", "--no-header", *tests)
        if code:
            tail = "\n".join(output.splitlines()[-MAX_LINES:])
            problems.append(f"pytest {' '.join(tests)}:\n{tail}")
    if problems:
        problems.append(NOTE)
        feedback = {
            "decision": "block",
            "reason": "\n\n".join(problems),
            "systemMessage": f"{path}: ruff or related tests fail.",
        }
        print(json.dumps(feedback))
    return 0


if __name__ == "__main__":
    sys.exit(main())
