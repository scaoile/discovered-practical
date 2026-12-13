# Expected output — sample export as of 2026-11-30

This is the hand-checkable golden reference for `docs/practical-exercise-sample-export.csv`. It is calculated from the rules in [ADR-0003](adr/0003-stuck-policy.md) and the identity rules in [ADR-0001](adr/0001-application-identity.md), independently of the tool. The tool must match it exactly.

**Command:** `python stuck.py docs/practical-exercise-sample-export.csv --as-of 2026-11-30 --out output/`

**Expected exit code:** `0`

## Run-level counts

| Measure | Expected |
|---|---:|
| Rows read | 47 |
| Exact duplicate rows removed | 1 |
| Unique rows | 46 |
| Conflicts (same person + job, different status) | 2 pairs / 4 rows |
| Applications after duplicate and conflict handling | 42 |
| Stuck applications | 26 |
| Applications with no status date (needs checking) | 5 |
| Applications not stuck | 11 |
| Unassigned applications | 10 |
| Unrecognised statuses | 0 |
| Future-dated rows | 0 |
| Missing hiring manager | 10 |
| Missing status date | 5 |
| Blank assessment score | 11 (informational; score is not used) |
| Date formats seen | ISO 20, D Mon YYYY 13, M/D/YYYY 9, blank 5 |
| Stale-export warning | none: newest status date equals the as-of date |

**Reconciliation:** 47 rows − 1 exact duplicate = 46 unique rows. 46 unique rows − 4 conflict rows = 42 applications. 42 applications = 26 stuck + 5 undated + 11 not stuck.

## Per-manager expectation

| Manager | Applications | Stuck | Needs checking | Not stuck | Page |
|---|---:|---:|---:|---:|---|
| Dana Wu | 20 | 14 | 2 | 4 | `manager-dana-wu.html` |
| Mike Torres | 12 | 6 | 2 | 4 | `manager-mike-torres.html` |
| Unassigned | 10 | 6 | 1 | 3 | `unassigned.html` |
| **Total** | **42** | **26** | **5** | **11** | |

Mike Torres's application count excludes the two conflict pairs, which are reported separately.

## Stuck rows

### Dana Wu — 14 stuck

| Candidate | Job | Status | Days in status | Why | Next action |
|---|---|---|---:|---|---|
| Kai Lopez | Office Assistant | Interview Scheduled | 20 | Interview booked 20 days ago; no outcome recorded | Confirm it happened and record the outcome |
| Ana Kim | Customer Service Rep | Send Assessment | 19 | Assessment not sent for 19 days | Send the assessment, or reject |
| Pia Patel | Customer Service Rep | Offer Sent | 19 | Offer sent 19 days ago; no response recorded | Chase the decision / confirm start date |
| Nia Brown | Office Assistant | Send Assessment | 18 | Assessment not sent for 18 days | Send the assessment, or reject |
| Sam Santos | Office Assistant | Interview Scheduled | 16 | Interview booked 16 days ago; no outcome recorded | Confirm it happened and record the outcome |
| Dev Garcia | Customer Service Rep | Offer Sent | 15 | Offer sent 15 days ago; no response recorded | Chase the decision / confirm start date |
| Carla Garcia | Office Assistant | Offer Sent | 12 | Offer sent 12 days ago; no response recorded | Chase the decision / confirm start date |
| Omar Patel | Office Assistant | Assessment Completed | 11 | Assessment finished 11 days ago; no call recorded | Call to book an interview, or reject |
| Tara Lee | Office Assistant | Send Assessment | 11 | Assessment not sent for 11 days | Send the assessment, or reject |
| Ana Patel | Customer Service Rep | Interview Scheduled | 9 | Interview booked 9 days ago; no outcome recorded | Confirm it happened and record the outcome |
| Ivan Santos | Office Assistant | Assessment Completed | 4 | Assessment finished 4 days ago; no call recorded | Call to book an interview, or reject |
| Lena Smith | Customer Service Rep | Assessment Completed | 3 | Assessment finished 3 days ago; no call recorded | Call to book an interview, or reject |
| Carla Patel | Office Assistant | Assessment Completed | 2 | Assessment finished 2 days ago; no call recorded | Call to book an interview, or reject |
| Marco Reyes | Customer Service Rep | New candidate | 2 | New applicant; no contact recorded for 2 days | Review and contact, or reject |

### Mike Torres — 6 stuck

| Candidate | Job | Status | Days in status | Why | Next action |
|---|---|---|---:|---|---|
| Kai Brown | Plumber | Interview Requested | 19 | Interview requested 19 days ago; not booked | Send booking link / call to schedule |
| Hana Lee | HVAC Technician | Send Assessment | 18 | Assessment not sent for 18 days | Send the assessment, or reject |
| Rosa Lopez | HVAC Technician | Assessment Completed | 18 | Assessment finished 18 days ago; no call recorded | Call to book an interview, or reject |
| Lena Lee | Plumber | Interview Requested | 15 | Interview requested 15 days ago; not booked | Send booking link / call to schedule |
| Hana Lopez | HVAC Technician | Send Assessment | 5 | Assessment not sent for 5 days | Send the assessment, or reject |
| Pia Kim | Plumber | Assessment Completed | 2 | Assessment finished 2 days ago; no call recorded | Call to book an interview, or reject |

### Unassigned — 6 stuck

| Candidate | Job | Status | Days in status | Why | Next action |
|---|---|---|---:|---|---|
| Hana Nguyen | Electrician | New candidate | 15 | New applicant; no contact recorded for 15 days | Review and contact, or reject |
| Ben Kim | Electrician | New candidate | 12 | New applicant; no contact recorded for 12 days | Review and contact, or reject |
| Lena Lee | Electrician | Interview Scheduled | 10 | Interview booked 10 days ago; no outcome recorded | Confirm it happened and record the outcome |
| Hana Smith | Electrician | Assessment Completed | 9 | Assessment finished 9 days ago; no call recorded | Call to book an interview, or reject |
| Eli Garcia | Electrician | Assessment Completed | 8 | Assessment finished 8 days ago; no call recorded | Call to book an interview, or reject |
| Ana Smith | Electrician | Send Assessment | 4 | Assessment not sent for 4 days | Send the assessment, or reject |

## Needs checking — missing status date

These are not counted as stuck. They belong on the exceptions page, and on the manager's page in a separate appendix (no run diagnostics).

| Manager | Candidate | Job | Status | Issue |
|---|---|---|---|---|
| Dana Wu | Pia Lee | Customer Service Rep | Interview Requested | Missing status date; cannot age |
| Dana Wu | Quinn Santos | Office Assistant | Send Assessment | Missing status date; cannot age |
| Mike Torres | Carla Nguyen | HVAC Technician | Interview Scheduled | Missing status date; cannot age |
| Mike Torres | Lena Lee | HVAC Technician | Interview Requested | Missing status date; cannot age |
| Unassigned | Eli Kim | Electrician | Offer Sent | Missing status date; cannot age |

## Conflicts — excluded from manager lists

Both records are shown on the exceptions page. Neither row is treated as the current status, and neither appears on a manager's stuck list.

| Manager | Candidate | Job | Status | Status date | Days in status |
|---|---|---|---|---|---:|
| Mike Torres | Rosa Lopez | Plumber | Interview Scheduled | 2026-11-17 | 13 |
| Mike Torres | Rosa Lopez | Plumber | New candidate | 2026-11-28 | 2 |
| Mike Torres | Tara Reyes | HVAC Technician | New candidate | 30 Nov 2026 | 0 |
| Mike Torres | Tara Reyes | HVAC Technician | Offer Sent | 24 Nov 2026 | 6 |

## Exact duplicate — collapsed

| Candidate | Job | Status | Status date | Manager |
|---|---|---|---|---|
| Hana Lee | HVAC Technician | Send Assessment | 12 Nov 2026 | Mike Torres |

The duplicate is counted once in the summary and does not appear in the stuck list twice.

## Unassigned verification

The unassigned page shows the six stuck rows and the one needs-checking row; this table adds the three unassigned rows that are not stuck so the routing can be checked.

| Candidate | Job | Status | Status date | Outcome |
|---|---|---|---|---|
| Ana Smith | Electrician | Send Assessment | 11/26/2026 | Stuck (4 days) |
| Ben Kim | Electrician | New candidate | 11/18/2026 | Stuck (12 days) |
| Eli Garcia | Electrician | Assessment Completed | 22 Nov 2026 | Stuck (8 days) |
| Eli Kim | Electrician | Offer Sent | blank | Needs checking (missing date) |
| Hana Nguyen | Electrician | New candidate | 11/15/2026 | Stuck (15 days) |
| Hana Smith | Electrician | Assessment Completed | 21 Nov 2026 | Stuck (9 days) |
| Lena Lee | Electrician | Interview Scheduled | 2026-11-20 | Stuck (10 days) |
| Pia Lee | Electrician | Assessment Completed | 11/30/2026 | Not stuck (0 days) |
| Pia Lopez | Electrician | Interview Scheduled | 2026-11-30 | Not stuck (0 days) |
| Rosa Smith | Electrician | Offer Sent | 29 Nov 2026 | Not stuck (1 day) |

## Not stuck — must be absent from stuck lists

| Manager | Candidate | Job | Status | Status date | Days | Reason excluded |
|---|---|---|---|---|---:|---|
| Dana Wu | Eli Kim | Office Assistant | Interview Scheduled | 29 Nov 2026 | 1 | Below 7-day threshold |
| Dana Wu | Marco Garcia | Office Assistant | Interview Scheduled | 2026-11-28 | 2 | Below 7-day threshold |
| Dana Wu | Quinn Brown | Customer Service Rep | Rejected | 2026-11-11 | — | Terminal |
| Dana Wu | Tara Smith | Office Assistant | Send Assessment | 2026-11-29 | 1 | Below 2-day threshold |
| Mike Torres | Eli Santos | HVAC Technician | Rejected | 11/14/2026 | — | Terminal |
| Mike Torres | Fay Lopez | HVAC Technician | Rejected | 26 Nov 2026 | — | Terminal |
| Mike Torres | Ivan Santos | Plumber | Interview Scheduled | 11/25/2026 | 5 | Below 7-day threshold |
| Mike Torres | Jade Lee | HVAC Technician | Rejected | 27 Nov 2026 | — | Terminal |
| Unassigned | Pia Lee | Electrician | Assessment Completed | 11/30/2026 | 0 | Below 2-day threshold |
| Unassigned | Pia Lopez | Electrician | Interview Scheduled | 2026-11-30 | 0 | Below 7-day threshold |
| Unassigned | Rosa Smith | Electrician | Offer Sent | 29 Nov 2026 | 1 | Below 7-day threshold |

## Specific rows to hand-check

- **Hana Lee** appears once, not twice: the exact duplicate is collapsed.
- **Rosa Lopez / Plumber** is absent from every stuck list: its two records conflict. **Rosa Lopez / HVAC Technician** is still on Mike Torres's list at 18 days, because that is a different application.
- **Tara Reyes** is absent from every stuck list: the `Offer Sent` and `New candidate` records conflict.
- **Pia Lee** has two applications: the Customer Service Rep role is undated and needs checking; the Electrician role is 0 days old and not stuck.
- **Lena Lee** has three applications: HVAC Technician undated (needs checking), Plumber on Mike's list at 15 days, Electrician on the unassigned list at 10 days.
- **Eli Kim** has two applications: Office Assistant at 1 day is not stuck; Electrician is undated and unassigned.
- **Ivan Santos** has two applications: Plumber at 5 days is below the 7-day threshold; Office Assistant is on Dana's list at 4 days.
- **Marco Reyes** is included at exactly 2 days because `New candidate` has a 2-day threshold.
- **Carla Patel**, **Pia Kim** and **Hana Lopez** prove the 2-day and 3-day tiers can produce rows earlier than a week.
- **Pia Lee / Electrician** and **Pia Lopez** are 0 days old and must not appear as stuck.
- **Quinn Santos** is undated and on Dana's page appendix; **Eli Kim / Electrician** is undated and on the unassigned page.
- **All four Rejected rows** must be absent from every stuck list.
- **No conflict rows** may appear on a manager page.
- At as-of 2026-11-30 there is no stale-export warning. Run against 2026-12-14 and the warning must appear because the newest status date is 14 days older; the stuck counts will also change, so those counts are not golden.

## Expected `summary.json` shape

```json
{
  "schema_version": 1,
  "as_of": "2026-11-30",
  "counts": {
    "rows_read": 47,
    "exact_duplicates": 1,
    "unique_rows": 46,
    "conflicts": 2,
    "conflict_rows": 4,
    "applications": 42,
    "stuck": 26,
    "undated": 5,
    "not_stuck": 11,
    "unassigned": 10,
    "unknown_status": 0,
    "future_dates": 0
  },
  "managers": [
    { "name": "Dana Wu", "applications": 20, "stuck": 14, "needs_checking": 2, "page": "manager-dana-wu.html" },
    { "name": "Mike Torres", "applications": 12, "stuck": 6, "needs_checking": 2, "page": "manager-mike-torres.html" },
    { "name": "Unassigned", "applications": 10, "stuck": 6, "needs_checking": 1, "page": "unassigned.html" }
  ]
}
```

## Page-level expectations

- `index.html`: 42 applications checked, 26 stuck, 5 undated, 2 conflicts, 1 duplicate removed, 10 unassigned, 3 manager pages, no stale warning, date formats seen.
- `manager-dana-wu.html`: 14 stuck rows, 2 needs-checking rows, no diagnostics.
- `manager-mike-torres.html`: 6 stuck rows, 2 needs-checking rows, no diagnostics, no Rosa Lopez / Plumber or Tara Reyes conflict rows.
- `unassigned.html`: 6 stuck rows, 1 needs-checking row, no diagnostics.
- Every manager page: inline content styles, Copy for email button with a working fallback, subject-prefilled mailto with no recipient, print CSS, no external assets.
