"""Golden-file test for the sample export at --as-of 2026-11-30.

This is deliberately red until the pipeline stages are implemented.  It reads
docs/expected-sample-2026-11-30.md and fails with an explicit message when it
reaches a T01 scaffold stub, rather than duplicating the expected numbers.
"""

import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

from stucktool import DateOrder, RunRequest, run
from tests import golden_reference, html_tables

REPO_ROOT = Path(__file__).resolve().parents[1]
GOLDEN_PATH = REPO_ROOT / "docs" / "expected-sample-2026-11-30.md"
SAMPLE_PATH = REPO_ROOT / "docs" / "practical-exercise-sample-export.csv"
AS_OF = date(2026, 11, 30)


def _collapse(value: str) -> str:
    return " ".join(value.split())


def _days(value: str) -> Optional[int]:
    digits = "".join(character for character in value if character.isdigit())
    return int(digits) if digits else None


class GoldenReferenceFileTest(unittest.TestCase):
    """The test fixture itself must be complete and self-consistent."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.golden = golden_reference.load(GOLDEN_PATH)

    def test_reference_contains_the_expected_headline_result(self) -> None:
        self.assertEqual(47, self.golden.counts["rows_read"])
        self.assertEqual(1, self.golden.counts["exact_duplicates"])
        self.assertEqual(46, self.golden.counts["unique_rows"])
        self.assertEqual(2, self.golden.counts["conflicts"])
        self.assertEqual(4, self.golden.counts["conflict_rows"])
        self.assertEqual(42, self.golden.counts["applications"])
        self.assertEqual(26, self.golden.counts["stuck"])
        self.assertEqual(5, self.golden.counts["undated"])
        self.assertEqual(11, self.golden.counts["not_stuck"])
        self.assertEqual(10, self.golden.counts["unassigned"])
        self.assertEqual(0, self.golden.counts["unknown_status"])
        self.assertEqual(0, self.golden.counts["future_dates"])
        self.assertEqual(2, len(self.golden.conflicts) // 2)
        self.assertEqual(5, len(self.golden.needs_checking))

    def test_reference_counts_reconcile(self) -> None:
        counts = self.golden.counts
        self.assertEqual(
            counts["unique_rows"],
            counts["rows_read"] - counts["exact_duplicates"],
        )
        self.assertEqual(
            counts["applications"],
            counts["unique_rows"] - counts["conflict_rows"],
        )
        self.assertEqual(
            counts["applications"],
            counts["stuck"] + counts["undated"] + counts["not_stuck"],
        )
        self.assertEqual(
            counts["applications"],
            sum(manager.applications for manager in self.golden.managers),
        )
        self.assertEqual(
            counts["stuck"],
            sum(manager.stuck for manager in self.golden.managers),
        )
        self.assertEqual(
            counts["undated"],
            sum(manager.needs_checking for manager in self.golden.managers),
        )
        self.assertEqual(
            counts["not_stuck"],
            sum(manager.not_stuck for manager in self.golden.managers),
        )

    def test_reference_stuck_rows_match_manager_totals(self) -> None:
        self.assertEqual(26, sum(len(rows) for rows in self.golden.stuck.values()))
        for manager in self.golden.managers:
            self.assertEqual(manager.stuck, len(self.golden.stuck[manager.name]))


class GoldenSampleTest(unittest.TestCase):
    """The real tool must reproduce the golden reference exactly."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.golden = golden_reference.load(GOLDEN_PATH)

    def _run_sample(self, out_dir: Path):
        request = RunRequest(
            input_path=SAMPLE_PATH,
            out_dir=out_dir,
            as_of=AS_OF,
            date_order=DateOrder.AUTO,
        )
        try:
            return run(request)
        except NotImplementedError as exc:
            self.fail(
                "T01 scaffold: the pipeline reached a stubbed stage before it "
                "could produce the golden result: {0}".format(exc)
            )

    def _compare_counts(self, actual: Dict[str, int]) -> None:
        expected_counts = self.golden.summary.get("counts", {})
        for key, expected in expected_counts.items():
            self.assertIn(key, actual, "summary counts are missing {0}".format(key))
            self.assertEqual(
                expected,
                actual[key],
                "summary count {0}: expected {1}, got {2}".format(
                    key, expected, actual[key]
                ),
            )

    def _compare_summary(self, summary: Dict[str, object]) -> None:
        for key, expected in self.golden.summary.items():
            if key == "counts":
                self._compare_counts(summary.get("counts", {}))
            else:
                self.assertEqual(
                    expected,
                    summary.get(key),
                    "summary field {0} does not match the golden reference".format(key),
                )

    def _table_rows(self, table, columns: List[str]) -> List[List[str]]:
        indexes = [table.column_index(column) for column in columns]
        rows: List[List[str]] = []
        for row in table.body:
            if not any(cell.strip() for cell in row):
                continue
            rows.append(
                [
                    _collapse(row[index]) if index < len(row) else ""
                    for index in indexes
                ]
            )
        return rows

    def _compare_stuck_rows(self, manager, document) -> None:
        table = document.table_with(
            ["Candidate", "Job", "Status", "Days in status", "Why", "Next action"]
        )
        self.assertIsNotNone(
            table,
            "{0} has no stuck table with the golden columns".format(manager.name),
        )
        actual = self._table_rows(
            table,
            ["Candidate", "Job", "Status", "Days in status", "Why", "Next action"],
        )
        expected = [
            [
                row.candidate,
                row.job,
                row.status,
                str(row.days),
                row.why,
                row.action,
            ]
            for row in self.golden.stuck.get(manager.name, [])
        ]
        actual = [
            row[:3] + [str(_days(row[3])), row[4], row[5]] for row in actual
        ]
        self.assertEqual(
            expected,
            actual,
            "stuck rows on {0} do not match the golden reference".format(manager.page),
        )

    def _compare_needs_checking(self, manager, document) -> None:
        expected = [
            [
                row.candidate,
                row.job,
                row.status,
                row.issue,
            ]
            for row in self.golden.needs_checking
            if row.manager == manager.name
        ]
        table = document.table_with(["Candidate", "Job", "Status", "Issue"])
        if not expected:
            return
        self.assertIsNotNone(
            table,
            "{0} has needs-checking rows but no appendix table".format(manager.name),
        )
        actual = self._table_rows(table, ["Candidate", "Job", "Status", "Issue"])
        self.assertEqual(
            expected,
            actual,
            "needs-checking rows on {0} do not match the golden reference".format(
                manager.page
            ),
        )

    def test_sample_at_as_of_2026_11_30_matches_golden_reference(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            out_dir = Path(temp_dir) / "output"
            outcome = self._run_sample(out_dir)

            self.assertEqual(0, outcome.exit_code)
            summary_path = out_dir / "summary.json"
            self.assertTrue(summary_path.exists(), "summary.json was not written")
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            self._compare_summary(summary)

            index_path = out_dir / "index.html"
            self.assertTrue(index_path.exists(), "index.html was not written")
            index = html_tables.read(index_path.read_text(encoding="utf-8"))
            for manager in self.golden.managers:
                self.assertTrue(
                    any(link.endswith(manager.page) for link in index.links),
                    "index.html does not link {0}".format(manager.page),
                )
            for name in ("Rosa Lopez", "Tara Reyes"):
                self.assertIn(
                    name,
                    index.text,
                    "index.html does not show the conflict record for {0}".format(name),
                )

            for manager in self.golden.managers:
                page_path = out_dir / manager.page
                self.assertTrue(
                    page_path.exists(),
                    "{0} was not written".format(manager.page),
                )
                page_text = page_path.read_text(encoding="utf-8")
                document = html_tables.read(page_text)
                self._compare_stuck_rows(manager, document)
                self._compare_needs_checking(manager, document)


if __name__ == "__main__":
    unittest.main()
