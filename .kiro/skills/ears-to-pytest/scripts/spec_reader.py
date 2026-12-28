"""Shared parsing of Kiro specs. Standard library only, no network, read-only."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

REQUIREMENT = r"[A-Z]{2,5}(?:-NFR)?-\d{2}"
CRITERION_LINE = re.compile(rf"^\d+\.\s+\(({REQUIREMENT}\.\d+)\)\s+(.+?)\s*$")
HEADING = re.compile(rf"^###\s+(.+?)\s+\(({REQUIREMENT})\)\s*$")
TASK_LINE = re.compile(r"^- \[(?P<done>[ xX])\]\*?\s+[\d.]+\s+(?P<title>.+?)\s*$")
TASK_ID = re.compile(r"\bT-\d+\b")
# TRK-04, TRK-04.5, TRK-04.1–04.6, TRK-04.1–TRK-04.6 (hyphen or en dash)
REFERENCE = re.compile(
    rf"(?P<req>{REQUIREMENT})"
    rf"(?:\.(?P<first>\d+)(?:\s*[–-]\s*(?:(?:{REQUIREMENT}|\d+)\.)(?P<last>\d+))?)?"
)


@dataclass(frozen=True)
class Criterion:
    id: str
    text: str
    spec: str

    @property
    def requirement(self) -> str:
        return self.id.rsplit(".", 1)[0]


@dataclass
class Requirement:
    id: str
    title: str
    spec: str
    path: Path
    section: str
    criteria: list[Criterion] = field(default_factory=list)


@dataclass
class Task:
    label: str
    title: str
    spec: str
    done: bool
    criteria: set[str] = field(default_factory=set)
    unknown: set[str] = field(default_factory=set)


def load_requirements(specs: Path) -> dict[str, Requirement]:
    """Return every requirement found in <specs>/*/requirements.md, keyed by ID."""
    found: dict[str, Requirement] = {}
    for path in sorted(specs.glob("*/requirements.md")):
        spec = path.parent.name
        current: Requirement | None = None
        section: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            heading = HEADING.match(line)
            if heading or (line.startswith("#") and not line.startswith("####")):
                if current:
                    current.section = "\n".join(section).strip()
                current, section = None, []
            if heading:
                title, req_id = heading.groups()
                if req_id in found:
                    raise ValueError(
                        f"{req_id} is defined twice: {found[req_id].path} and {path}"
                    )
                current = Requirement(req_id, title, spec, path, "")
                found[req_id] = current
            if current:
                section.append(line)
                match = CRITERION_LINE.match(line)
                if match:
                    current.criteria.append(Criterion(match[1], match[2], spec))
        if current:
            current.section = "\n".join(section).strip()
    return found


def all_criteria(requirements: dict[str, Requirement]) -> dict[str, Criterion]:
    return {c.id: c for r in requirements.values() for c in r.criteria}


def expand_references(
    text: str, requirements: dict[str, Requirement]
) -> tuple[set[str], set[str]]:
    """Expand IDs and ranges in text to criterion IDs. Returns (known, unknown).

    Only prefixes used by the specs count, so DEC-04, UTF-08 and similar are ignored.
    """
    prefixes = {r.split("-")[0] for r in requirements}
    criteria = all_criteria(requirements)
    known: set[str] = set()
    unknown: set[str] = set()
    for match in REFERENCE.finditer(text):
        req = match["req"]
        if req.split("-")[0] not in prefixes:
            continue
        if match["first"] is None:
            if req in requirements:
                known.update(c.id for c in requirements[req].criteria)
            else:
                unknown.add(req)
            continue
        first, last = int(match["first"]), int(match["last"] or match["first"])
        for number in range(first, last + 1):
            ref = f"{req}.{number}"
            (known if ref in criteria else unknown).add(ref)
    return known, unknown


def load_tasks(specs: Path, requirements: dict[str, Requirement]) -> list[Task]:
    """Return the tasks in <specs>/*/tasks.md with the criteria their _Requirements_ line cites."""
    tasks: list[Task] = []
    for path in sorted(specs.glob("*/tasks.md")):
        current: Task | None = None
        for line in path.read_text(encoding="utf-8").splitlines():
            match = TASK_LINE.match(line)
            if match:
                title = match["title"]
                task_id = TASK_ID.search(title)
                label = task_id[0] if task_id else title
                current = Task(label, title, path.parent.name, match["done"] != " ")
                tasks.append(current)
            elif current and "_Requirements:" in line:
                known, unknown = expand_references(line, requirements)
                current.criteria |= known
                current.unknown |= unknown
    return tasks
