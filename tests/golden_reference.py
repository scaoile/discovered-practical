"""Read docs/expected-sample-2026-11-30.md into structured expectations.

The golden test parses this file instead of duplicating its numbers, so there
is one source of truth for the expected result.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_COUNT_LABELS = {
    "Rows read": "rows_read",
    "Exact duplicate rows removed": "exact_duplicates",
    "Unique rows": "unique_rows",
    "Conflicts (same person + job, different status)": "conflicts",
    "Applications after duplicate and conflict handling": "applications",
    "Stuck applications": "stuck",
    "Applications with no status date (needs checking)": "undated",
    "Applications not stuck": "not_stuck",
    "Unassigned applications": "unassigned",
    "Unrecognised statuses": "unknown_status",
    "Future-dated rows": "future_dates",
    "Missing hiring manager": "missing_hiring_manager",
    "Missing status date": "missing_status_date",
    "Blank assessment score": "blank_assessment_score",
}

_MANAGER_HEADING = re.compile(r"^### (.+?) [\u2014\u2013-] (\d+) stuck\s*$")
_SEPARATOR = re.compile(r"^:?-{3,}:?$")


@dataclass(frozen=True)
class GoldenManager:
    name: str
    applications: int
    stuck: int
    needs_checking: int
    not_stuck: int
    page: str


@dataclass(frozen=True)
class GoldenStuckRow:
    candidate: str
    job: str
    status: str
    days: int
    why: str
    action: str


@dataclass(frozen=True)
class GoldenNeedsRow:
    manager: str
    candidate: str
    job: str
    status: str
    issue: str


@dataclass(frozen=True)
class GoldenConflictRow:
    manager: str
    candidate: str
    job: str
    status: str
    status_date: str
    days: Optional[int]


@dataclass
class GoldenReference:
    counts: Dict[str, int]
    managers: List[GoldenManager]
    stuck: Dict[str, List[GoldenStuckRow]]
    needs_checking: List[GoldenNeedsRow]
    conflicts: List[GoldenConflictRow]
    summary: Dict[str, Any]
    date_formats_raw: str


def _cells(line: str) -> List[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _is_separator(cells: List[str]) -> bool:
    filled = [cell for cell in cells if cell]
    return bool(filled) and all(_SEPARATOR.match(cell) for cell in filled)


def _table_after(lines: List[str], start: int) -> Tuple[List[List[str]], int]:
    index = start
    while index < len(lines) and not lines[index].lstrip().startswith("|"):
        index += 1
    rows: List[List[str]] = []
    while index < len(lines) and lines[index].lstrip().startswith("|"):
        cells = _cells(lines[index])
        if not _is_separator(cells):
            rows.append(cells)
        index += 1
    return rows, index


def _first_number(text: str) -> Optional[int]:
    match = re.search(r"\d[\d,]*", text)
    if match is None:
        return None
    return int(match.group(0).replace(",", ""))


def _all_numbers(text: str) -> List[int]:
    return [int(value.replace(",", "")) for value in re.findall(r"\d[\d,]*", text)]


def _find_heading(lines: List[str], prefix: str) -> int:
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            return index
    raise ValueError("golden reference is missing heading: {0}".format(prefix))


def _parse_counts(lines: List[str]) -> Tuple[Dict[str, int], str]:
    start = _find_heading(lines, "## Run-level counts")
    rows, _ = _table_after(lines, start + 1)
    counts: Dict[str, int] = {}
    date_formats_raw = ""
    for row in rows[1:]:
        if len(row) < 2:
            continue
        label, value = row[0], row[1]
        if label == "Date formats seen":
            date_formats_raw = value
            continue
        key = _COUNT_LABELS.get(label)
        if key is None:
            continue
        number = _first_number(value)
        if number is not None:
            counts[key] = number
        if label == "Conflicts (same person + job, different status)":
            numbers = _all_numbers(value)
            if len(numbers) >= 2:
                counts["conflict_rows"] = numbers[1]
    return counts, date_formats_raw


def _parse_managers(lines: List[str]) -> List[GoldenManager]:
    start = _find_heading(lines, "## Per-manager expectation")
    rows, _ = _table_after(lines, start + 1)
    managers: List[GoldenManager] = []
    for row in rows[1:]:
        if len(row) < 6:
            continue
        if "Total" in row[0]:
            continue
        managers.append(
            GoldenManager(
                name=row[0],
                applications=int(row[1]),
                stuck=int(row[2]),
                needs_checking=int(row[3]),
                not_stuck=int(row[4]),
                page=row[5].strip("`"),
            )
        )
    return managers


def _parse_stuck(lines: List[str]) -> Dict[str, List[GoldenStuckRow]]:
    start = _find_heading(lines, "## Stuck rows")
    stuck: Dict[str, List[GoldenStuckRow]] = {}
    index = start + 1
    while index < len(lines):
        match = _MANAGER_HEADING.match(lines[index])
        if match is None:
            if lines[index].startswith("## "):
                break
            index += 1
            continue
        manager = match.group(1).strip()
        rows, index = _table_after(lines, index + 1)
        parsed: List[GoldenStuckRow] = []
        for row in rows:
            if len(row) < 6 or row[0] == "Candidate":
                continue
            parsed.append(
                GoldenStuckRow(
                    candidate=row[0],
                    job=row[1],
                    status=row[2],
                    days=int(row[3]),
                    why=row[4],
                    action=row[5],
                )
            )
        stuck[manager] = parsed
    return stuck


def _parse_needs_checking(lines: List[str]) -> List[GoldenNeedsRow]:
    start = _find_heading(lines, "## Needs checking")
    rows, _ = _table_after(lines, start + 1)
    needs: List[GoldenNeedsRow] = []
    for row in rows[1:]:
        if len(row) < 5:
            continue
        needs.append(
            GoldenNeedsRow(
                manager=row[0],
                candidate=row[1],
                job=row[2],
                status=row[3],
                issue=row[4],
            )
        )
    return needs


def _parse_conflicts(lines: List[str]) -> List[GoldenConflictRow]:
    start = _find_heading(lines, "## Conflicts")
    rows, _ = _table_after(lines, start + 1)
    conflicts: List[GoldenConflictRow] = []
    for row in rows[1:]:
        if len(row) < 6:
            continue
        conflicts.append(
            GoldenConflictRow(
                manager=row[0],
                candidate=row[1],
                job=row[2],
                status=row[3],
                status_date=row[4],
                days=_first_number(row[5]),
            )
        )
    return conflicts


def _parse_summary(lines: List[str]) -> Dict[str, Any]:
    start = _find_heading(lines, "## Expected `summary.json` shape")
    fence = None
    for index in range(start + 1, len(lines)):
        if lines[index].strip() == "```json":
            fence = index + 1
            break
    if fence is None:
        raise ValueError("golden reference has no summary.json code block")
    body: List[str] = []
    for line in lines[fence:]:
        if line.strip() == "```":
            break
        body.append(line)
    return json.loads("\n".join(body))


def load(path: Path) -> GoldenReference:
    lines = path.read_text(encoding="utf-8").splitlines()
    counts, date_formats_raw = _parse_counts(lines)
    return GoldenReference(
        counts=counts,
        managers=_parse_managers(lines),
        stuck=_parse_stuck(lines),
        needs_checking=_parse_needs_checking(lines),
        conflicts=_parse_conflicts(lines),
        summary=_parse_summary(lines),
        date_formats_raw=date_formats_raw,
    )
