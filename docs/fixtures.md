# Fixture matrix

Each fixture is a small, named CSV under `tests/fixtures/`. The test suite asserts the exit code and `summary.json` values, and compares the sample output to the golden reference in [`expected-sample-2026-11-30.md`](expected-sample-2026-11-30.md). A fixture is only useful if its expected result is written down before the code runs.

The 10,000-row file is generated at test time by `tools/generate_large_fixture.py` into a temp directory. The generator is committed; the generated CSV is not.

| Fixture | What it proves | Expected result |
|---|---|---|
| `sample.csv` (the customer export) | End-to-end golden result | Exit 0; 47 rows, 42 applications, 26 stuck, 5 undated, 2 conflicts, 1 exact duplicate, 0 unknown, 0 future; matches the golden file exactly |
| `blank_emails.csv` | Name fallback and identity reporting | Exit 0; blank-email rows are classified and marked name-matched; a blank email whose name + job matches an email row is reported as a possible duplicate, not merged; a blank name with an email is displayed by email and flagged; a row with neither is an exception |
| `large_10k.csv` | Scale | Generated, not committed; exit 0; deterministic counts; under 5 seconds and under 200 MB on the evaluator machine; no output truncation |
| `empty.csv` | Zero-byte input is not a zero-stuck week | Exit 1; no output directory written; message says the file is empty |
| `header_only.csv` | A valid export with no rows | Exit 0; 0 applications; index says there were no applicant rows; no manager pages |
| `whitespace_only.csv` | Whitespace is not data | Exit 1; no output |
| `reordered_extra.csv` | Column order and unknown columns | Exit 0; same stuck rows as the sample; extra column listed in the summary and ignored |
| `bom.csv` | UTF-8 BOM | Exit 0; identical results to the sample; encoding reported as UTF-8 with BOM |
| `cp1252.csv` | Legacy Windows export | Exit 0; accented names decode correctly; a warning says cp1252 was used instead of UTF-8 |
| `contradictory_dates.csv` | Ambiguous slash order | Without `--date-order`: exit 1, no output, every offending row number and raw value listed. With `--date-order mdy`: exit 0, rows impossible as month-first become exceptions. With `--date-order dmy`: exit 0, the mirror case |
| `near_iso_dates.csv` | `2026/11/12` handling | Exit 0; year-first slash dates parse as ISO variants; `2026.11.12`, `20261112`, timestamps and two-digit years become row exceptions |
| `future_dates.csv` | Future dates are data errors | Exit 0; future rows are exceptions; no negative days and no stuck rows from them |
| `same_name_different_email.csv` | Same name is not the same person | Exit 0; two separate applications, both listed if both stuck; no merge |
| `zero_stuck.csv` | Success with nothing to send | Exit 0; index contains the exact "No stuck candidates" success wording; manager pages say no stuck candidates; no empty-page ambiguity |
| `unknown_status.csv` | New statuses are not guessed | Exit 0; row is an exception with the raw status; not counted as stuck |
| `missing_status.csv` | Missing status is unclassifiable | Exit 0; exception; manager appendix when a manager is known |
| `html_injection.csv` | Candidate data is untrusted | Exit 0; `<script>` and quotes in names are escaped; no executable markup in any page |
| `unicode_managers.csv` | Safe filenames | Exit 0; ASCII slugs, reserved names avoided, collisions get deterministic suffixes, pages link correctly |
| `slug_collision.csv` | Two managers map to one slug | Exit 0; distinct filenames, no overwrite, collision reported in the summary |
| `all_unusable.csv` | A file with rows but no usable applications | Exit 1; no output; message distinguishes this from a valid empty week |
| `missing_required_column.csv` | Schema drift | Exit 1; lists the columns found and the columns missing |
| `duplicate_headers.csv` | Headers differing only by case or spacing | Exit 1; identifies both headers as a collision |
| `stale_export.csv` | The stale-export warning | Exit 0; warning says the newest status date is more than 7 days older than the as-of date |
| `very_old_date.csv` | Implausibly old dates | Exit 0; row still aged and flagged "check this date"; not silently discarded |
| `output_lifecycle` (integration, not a CSV) | Stale pages and failed runs | A successful rerun with fewer managers removes the old generated page; a failing rerun leaves the previous output untouched |
| Manual copy check | The `file://` clipboard path | The Copy for email button copies a rich table in Chrome and Edge (required) and Firefox (best effort); paste into a contenteditable and, if available, Gmail/Outlook web. Fallback path tested with the Clipboard API disabled. `manual-checks.md` records the browsers actually tested |

## Fixture rules

- Every fixture has a one-line purpose and an expected outcome in this table before it is used as evidence.
- The sample is not copied into `tests/fixtures/`; tests point at `docs/practical-exercise-sample-export.csv` so there is one source of truth.
- `large_10k.csv` is generated with a fixed seed so failures are reproducible; the file itself is gitignored.
- The contradictory-date fixture must include at least one date that is valid only as month-first and one that is valid only as day-first; otherwise it is not testing contradiction.
- The blank-email fixture must include four cases: blank email only, blank email matching an email row, blank name with email, and both blank.
