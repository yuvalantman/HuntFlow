"""Architecture test for the layering rule.

Verifies: conventions.md (layers). Services own the business rules and must
not import web, MCP or template frameworks.
"""

import ast
from pathlib import Path

FORBIDDEN_MODULES = frozenset({"fastapi", "fastmcp", "jinja2"})
SERVICES_DIR = Path(__file__).resolve().parents[2] / "app" / "services"


def find_forbidden_imports(directory: Path) -> list[tuple[Path, str]]:
    """Return (file, module) for each forbidden top-level import under directory."""
    found: list[tuple[Path, str]] = []
    for path in sorted(directory.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                # level > 0 is a relative import, never a third-party package
                names = [node.module] if node.module and node.level == 0 else []
            else:
                continue
            for name in names:
                if name.split(".")[0] in FORBIDDEN_MODULES:
                    found.append((path, name))
    return found


def test_services_do_not_import_web_frameworks() -> None:
    """conventions.md (layers): app/services imports no fastapi, fastmcp or jinja2."""
    assert SERVICES_DIR.is_dir()
    offenders = find_forbidden_imports(SERVICES_DIR)
    assert not offenders, "Forbidden imports in app/services: " + ", ".join(
        f"{path.relative_to(SERVICES_DIR.parents[1])} imports {module}"
        for path, module in offenders
    )


def test_check_detects_forbidden_imports(tmp_path: Path) -> None:
    """conventions.md (layers): the check fails when a forbidden import exists."""
    (tmp_path / "ok.py").write_text("import os\nfrom app.models import x\n")
    (tmp_path / "a.py").write_text("import fastapi\n")
    (tmp_path / "b.py").write_text("from fastmcp.server import FastMCP\n")
    (tmp_path / "c.py").write_text("import jinja2.nativetypes\n")
    found = {(p.name, m) for p, m in find_forbidden_imports(tmp_path)}
    assert found == {
        ("a.py", "fastapi"),
        ("b.py", "fastmcp.server"),
        ("c.py", "jinja2.nativetypes"),
    }
