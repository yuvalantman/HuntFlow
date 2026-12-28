"""Print one requirement exactly as the spec states it, plus the tasks that cover it.

Usage: uv run python .kiro/skills/ears-to-pytest/scripts/extract_criteria.py TRK-04
Exit codes: 0 found, 2 unknown ID or missing specs.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from spec_reader import load_requirements, load_tasks


def linked_decisions(section: str, spec_path: Path) -> list[str]:
    """Return the full text of decisions the section links to, e.g. open-decisions.md#dec-02."""
    blocks: list[str] = []
    seen: set[tuple[Path, str]] = set()
    for target, anchor in re.findall(r"\]\(([^)#\s]+\.md)#([\w-]+)\)", section):
        path = (spec_path.parent / target).resolve()
        if (
            (path, anchor) in seen
            or not re.fullmatch(r"dec-\d+", anchor)
            or not path.is_file()
        ):
            continue
        seen.add((path, anchor))
        text = path.read_text(encoding="utf-8")
        match = re.search(
            rf"^## {re.escape(anchor)}\s*$.*?(?=^## |\Z)",
            text,
            re.MULTILINE | re.DOTALL | re.IGNORECASE,
        )
        if match:
            blocks.append(match[0].strip())
    return blocks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "requirement", help="requirement or criterion ID, e.g. TRK-04 or TRK-04.5"
    )
    parser.add_argument("--specs", type=Path, default=Path(".kiro/specs"))
    args = parser.parse_args(argv)

    requirements = load_requirements(args.specs)
    if not requirements:
        print(
            f"No requirements found under {args.specs}. Run from the repository root.",
            file=sys.stderr,
        )
        return 2
    wanted = args.requirement.strip().upper()
    req_id, _, number = wanted.partition(".")
    requirement = requirements.get(req_id)
    if requirement is None or (
        number and wanted not in {c.id for c in requirement.criteria}
    ):
        print(
            f"{wanted} is not defined. Known requirements: {', '.join(sorted(requirements))}",
            file=sys.stderr,
        )
        return 2

    tasks = load_tasks(args.specs, requirements)
    print(f"Source: {requirement.path.as_posix()}\n")
    print(requirement.section)
    print("\n## Tasks per criterion\n")
    for criterion in requirement.criteria:
        if number and criterion.id != wanted:
            continue
        citing = [
            f"{t.label}{' (done)' if t.done else ''}"
            for t in tasks
            if criterion.id in t.criteria
        ]
        print(f"- {criterion.id}: {', '.join(citing) or 'NO TASK'}")
    decisions = linked_decisions(requirement.section, requirement.path)
    if decisions:
        print("\n## Linked decisions\n")
        print("\n\n".join(decisions))
    return 0


if __name__ == "__main__":
    sys.exit(main())
