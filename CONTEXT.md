# Context — Weekly stuck-candidate report

**Status:** discovery / grilling, Round 3 preparation. Nothing built yet. Every locked decision is below; Round 1–2 ADRs are in `docs/adr/0001`–`0008`.
**Last updated:** 2026-12-14

## The ask

The customer's office manager exports applicants every Monday, works out who is stuck, and emails each hiring manager a list. We are replacing the manual sort-and-email step with a tool that reads the CSV and produces one ready-to-send list per hiring manager.

## What the sample export actually contains

- 47 data rows, 7 columns, CRLF line endings, no BOM, trailing blank line.
- Columns: `Candidate Name`, `Email`, `Job Title`, `Hiring Manager`, `Status`, `Status Date`, `Assessment Score`.
- No application date, candidate ID, requisition/job ID, hiring-manager email, interview date, or status history.
- Seven statuses: Interview Scheduled (10), Send Assessment (9), Assessment Completed (9), Offer Sent (6), New candidate (5), Interview Requested (4), Rejected (4).
- Three date formats plus blanks: ISO `2026-11-10` (20), `12 Nov 2026` (13), US `11/12/2026` (9), blank (5). Values such as `11/25` and `11/30` prove the slash format is month-first.
- Missing values: Hiring Manager 10/47 (21%), Status Date 5/47 (11%), Assessment Score 11/47 (23%). No blank emails in the sample.
- Two managers only: Dana Wu (20 applications), Mike Torres (12), plus 10 unassigned. All eight Electrician rows are unassigned.
- Exact duplicate row: Hana Lee / HVAC Technician / Send Assessment / 12 Nov 2026 appears twice.
- Same person + same job with contradictory statuses:
  - Rosa Lopez / Plumber: Interview Scheduled 17 Nov **and** New candidate 28 Nov.
  - Tara Reyes / HVAC Technician: Offer Sent 24 Nov **and** New candidate 30 Nov.
- Five people apply to two or three different jobs (Lena Lee, Rosa Lopez, Eli Kim, Pia Lee, Ivan Santos).
- Assessment Score is not evidence that an assessment happened: 2 of 9 Assessment Completed rows have no score, while 4 Send Assessment rows do have one.
- Maximum status date is 30 Nov 2026. Today is 14 Dec 2026.

At an as-of date of 30 Nov 2026, status ages run from 0 to 20 days. At today's date every dated, non-rejected application is 14–34 days old. The sample looks completely different depending on the reference date, so tests must pin one.

## Where the sample data contradicts the brief

1. **"Last week's applicants" cannot be identified.** There is no application/created date, only a status date. The export also contains Offer Sent and Rejected rows older than a week, so it is not obviously a one-week applicant slice. We process every row in the file.
2. **"Invited to interview but never booked" has no matching status.** The nearest is `Interview Requested`; `Interview Scheduled` means it *was* booked.
3. **"Finished the assessment" has no matching status.** The nearest is `Assessment Completed`; `Send Assessment` is a separate queue.
4. **"Sitting in one status for more than a week" collides with unnamed statuses.** `New candidate`, `Send Assessment` and `Offer Sent` qualify; `Rejected` does not.
5. **"Emails each hiring manager" cannot be fully automated.** No manager email column, and 21% of rows have no manager.
6. **Status age is not total time in pipeline.** Without history, "days in status" is the only measurable age.
7. **Score cannot define "assessment finished".** See the blank/present mismatch above.
8. **"Two hours" is mostly routing and formatting, not analysis.** The sample yields 26 stuck rows at 30 Nov across two managers and an unassigned bucket.

## Locked decisions and priority

| ID | Decision | Priority | ADR |
|---|---|---|---|
| D1 | One row = one application; email + job title identity; exact duplicates collapsed; same person/different job separate; conflicting statuses to exceptions | Must | [0001](docs/adr/0001-application-identity.md) |
| D2 | As-of date defaults to run date, `--as-of` override, printed everywhere; warn when newest status date is more than 7 days older than as-of; future dates are exceptions; tests pin 2026-11-30 | Must | [0002](docs/adr/0002-as-of-date.md) |
| D3 | Status date = date the application entered its current status (assumed, customer question outstanding) | Must | Round 1 answer |
| D4 | Tiered stuck thresholds, configurable; outputs show days in status; documented as a superset of the literal ">7 days" rule | Must | [0003](docs/adr/0003-stuck-policy.md) |
| D5 | One HTML page per manager, `index.html`, and an unassigned page; inline content styles, copy-rich-HTML button, subject-only mailto, print CSS, no external dependencies | Must | [0004](docs/adr/0004-html-output.md) |
| D6 | Python 3.9+ standard-library CLI; `run.bat` and `run.sh`; clear version-check error; no package installs | Must | [0005](docs/adr/0005-python-stdlib-cli.md) |
| D7 | Blank email falls back to normalised name + job and is reported; name-matched vs email-matched potential duplicates are reported, not merged; blank name with email is displayed by email and flagged; conflicts shown with both records | Must | [0001](docs/adr/0001-application-identity.md) |
| D8 | Missing job/status/date and unrecognised status go to exceptions; rows with a known manager get a separate "Needs checking" appendix; future dates and unrecognised statuses stay on the exceptions page | Must | [0007](docs/adr/0007-report-lifecycle.md) |
| D9 | Strict date formats plus `YYYY/MM/DD`; hard fail on contradictory slash evidence with row list; `--date-order` resolves and turns impossible rows into exceptions; other near-ISO forms are exceptions | Must | [0006](docs/adr/0006-date-parsing-policy.md) |
| D10 | Read `utf-8-sig`, fall back to cp1252 strict, then cp1252 with replacement and a warning, never crash on bad bytes; headers differing only by case/spacing collide; required columns `Candidate Name`, `Job Title`, `Status`, `Status Date`; extra columns ignored and listed; header-only is success, zero-byte/whitespace-only/unusable is failure; exit 0/1 | Must | Decision log |
| D11 | Stable output directory, temp-dir build then file moves, manifest cleanup, safe ASCII slugs, collision suffixes, reserved names; failure leaves previous output untouched | Must | [0007](docs/adr/0007-report-lifecycle.md) |
| D12 | Index always states input, as-of, run time, counts, exceptions, per-manager links, definitions and next step; zero-stuck is an explicit success; `summary.json` has `schema_version: 1`; manager pages carry no run diagnostics | Must | [0007](docs/adr/0007-report-lifecycle.md) |
| D13 | One engine plus optional `config.json` for status names, thresholds, actions, terminal flags, column aliases, date order, title and optional job→manager map; no plugin system or server | Should | [0008](docs/adr/0008-reuse-boundary.md) |
| D14 | Ship with documented assumptions rather than blocking on customer answers; `OPEN-QUESTIONS.md` records question, impact and current assumption | Must | Decision log |

### Stuck policy

| Status | Stuck at | Suggested action |
|---|---:|---|
| `Assessment Completed` | ≥ 2 days | Call to book an interview, or reject |
| `Interview Requested` | ≥ 3 days | Send booking link / call to schedule |
| `Send Assessment` | ≥ 2 days | Send the assessment, or reject |
| `New candidate` | ≥ 2 days | Review and contact, or reject |
| `Interview Scheduled` | ≥ 7 days | Confirm it happened and record the outcome |
| `Offer Sent` | ≥ 7 days | Chase the decision / confirm start date |
| `Rejected` | never | — |

Unknown statuses are exceptions. Thresholds are calendar days, `>=`, and configurable.

## 5-hour cut line

The build target is roughly five hours. All **Must** decisions, the full fixture matrix and the golden sample output are inside the line. `D13` (external config) and the polish items are the buffer.

| Build area | Rough time |
|---|---:|
| CSV reading, encoding fallback, header mapping, column contract | 40 min |
| Date parsing, inference, contradictions, `--date-order` | 40 min |
| Identity, dedupe, conflicts, blank-email fallback | 35 min |
| Stuck rules and reasons/actions | 20 min |
| HTML renderer: manager, index, unassigned, copy fallback, mailto, print | 60 min |
| CLI, launchers, slugs, temp dir, manifest | 30 min |
| `summary.json` and zero-stuck states | 20 min |
| Tests, fixtures, golden output | 60 min |
| README and `OPEN-QUESTIONS.md` | 20 min |
| **Total** | **~5 h 05 m** |

**First cuts if the build runs long, in order:**

1. `D13` config → one `policy.py` with constants; keep the same defaults and document the reuse seam. Add the config file in the revision.
2. Manifest cleanup → remove only namespaced generated files, without a manifest.
3. Print polish → basic `@media print`, no page-break tuning.
4. Slug transliteration → ASCII-only slug plus a stable hash fallback.
5. Cross-browser copy evidence → Chrome/Edge only, with the fallback path still implemented.
6. Very-old-date warning → summary line only.

**Never cut:** zero-stuck wording, exceptions, conflict handling, copy fallback, encoding fallback, golden sample output, or the core fixtures.

**Could (explicitly out of v1):** more near-ISO date variants, manager email routing and auto-fill, `.eml`/PDF output, scheduling or inbox integration, a GUI, multi-file merge, and any AI-generated action text. These are the first things to trade away if the build expands; they are not dependencies of the must-have report.

## Definitions

See [GLOSSARY.md](GLOSSARY.md). The short version: an application is stuck when its status age meets the threshold for a non-terminal status; an exception is a row the tool refuses to classify silently.

## Golden reference and fixtures

[`docs/expected-sample-2026-11-30.md`](docs/expected-sample-2026-11-30.md) is the independent hand-checkable result for the sample at `--as-of 2026-11-30`: 47 rows, 42 applications, 26 stuck, 5 undated, 2 conflicts, 1 exact duplicate. It must be matched exactly.

[`docs/fixtures.md`](docs/fixtures.md) lists every messy-input fixture and the result it must produce, including the generated 10,000-row file, BOM, cp1252, contradictory dates, same-name/different-email, and zero-stuck.

## Published work

- [Spec #1](https://github.com/scaoile/discovered-practical/issues/1) — Weekly stuck-candidate report.
- T01 #2 — Walking skeleton and golden sample (startable now).
- T02 #3 — Trustworthy input files (blocked by T01).
- T03 #4 — Trustworthy dates (blocked by T01).
- T04 #5 — Trustworthy identity (blocked by T01).
- T05 #6 — Exception routing and manager appendix (blocked by T01).
- T06 #7 — Sendable page UX (blocked by T01).
- T07 #8 — Weekly rerun safety (blocked by T01).
- T08 #9 — Zero-stuck and summary contract (blocked by T01, T02, T05, T06).
- T09 #10 — Large-file path (blocked by T01, T02).
- T10 #11 — Config seam (blocked by T01, T03, T04, T05, T08).
- T11 #12 — Operator documentation (blocked by T01, T08).
- T12 #13 — Acceptance evidence (blocked by T02–T11).

## Open questions for the customer

1. What exactly does `Status Date` mean — the date the status changed, or the date of the event (e.g. the interview date for Interview Scheduled)?
2. Can you send a manager list (name → email) and tell us which manager owns jobs with no manager in the export, especially Electrician?
3. Does `Send Assessment` mean "we still need to send it", or "it has been sent and we are waiting"?
4. Does `New candidate` mean nobody has contacted them yet, and should untouched new applicants appear on a stuck list?
5. Is `Offer Sent` waiting on the candidate, and how long do you normally wait before chasing?
6. Is `Rejected` always final, and are there other terminal statuses (Hired, Withdrawn, Declined) that can appear?
7. When you say "more than a week", do you mean 7 calendar days, 7 business days, or a different limit for different statuses?
8. Which status(es) mean "finished the assessment" for your team, given that scores are sometimes blank on Assessment Completed and present before the assessment is sent?
9. Does the weekly export contain all open applications or only people who applied in the last week? If the latter, which column tells us the application date?
10. When the same person and job appear twice with different statuses (Rosa Lopez / Plumber, Tara Reyes / HVAC), are those separate applications/requisitions or a data error?
11. Should the office manager see unassigned and undated rows, or should the tool stop and ask for the data to be fixed first?
12. How are the emails sent today (Outlook, Gmail, other), and is a folder of HTML pages plus copy buttons useful, or would a different hand-off be better?

## Round 3 confirmations

- **Manager pages:** the "Needs checking" candidate appendix stays; it is not a run diagnostic. Run counts, warnings, formats and assumptions stay on `index.html` and in `summary.json`.
- **Sort order:** manager pages sort stuck rows by days in status descending, then candidate name; the index sorts managers alphabetically with Unassigned last.
- **Copy evidence:** Chrome and Edge are required; Firefox is best effort. `docs/evidence/manual-checks.md` records the browsers actually tested and the paste result.
- **Definition of done:** the golden sample, every fixture outcome, the row-accounting invariant, 10k performance, zero/empty/unusable distinctions, copy fallback, clean-machine README, Python 3.9 syntax, and no-network check all pass.
- **Fixtures:** accepted as listed in [`docs/fixtures.md`](docs/fixtures.md), including the generated 10k file, zero-stuck, unknown status, HTML injection, unicode managers and slug collisions.
- **Evidence:** `test-output.txt`, `manual-checks.md`, `hand-check.md`, and screenshots of index, manager page, print preview and copy result.

## Round 3 agenda

- Publish the spec and tickets after seam and blocking-edge approval.
- Build against the 5-hour cut line.
- Verify the golden sample and fixture matrix.
- Record the evidence package.
