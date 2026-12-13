# Stuck Candidate Report

The weekly report that turns a Discovered applicant export into one stuck-candidate list per hiring manager.

## Language

**Candidate**:
A person who has applied. One **candidate** may have several **applications**.
_Avoid_: Applicant, lead, person

**Application**:
One **candidate**'s pursuit of one job title; the unit the report evaluates and the **hiring manager** acts on.
_Avoid_: Row, record, applicant

**Hiring manager**:
The person accountable for a job's **applications** and the recipient of that job's **stuck** list.
_Avoid_: Manager, owner, recruiter

**Status**:
The current stage of an **application**, as exported by Discovered.
_Avoid_: Stage, state, phase

**Status date**:
The date the **application** entered its current **status**; assumed not to be the date of the underlying event.
_Avoid_: Last updated, activity date

**Status age**:
Whole calendar days from the **status date** to the **as-of date**; the same day is zero.
_Avoid_: Days stuck

**Days in status**:
The displayed form of **status age**.
_Avoid_: Days stuck, time in status

**As-of date**:
The date **status age** is measured against; the run date unless overridden.
_Avoid_: Report date, export date

**Stuck**:
An **application** in a non-terminal **status** whose **status age** meets that status's threshold.
_Avoid_: Overdue, stale, neglected

**Terminal status**:
A **status** after which no action is expected; currently `Rejected`.
_Avoid_: Closed, finished, done

**Exception**:
A row the tool cannot classify safely and reports for a human instead of guessing.
_Avoid_: Error, warning, skipped row

**Conflict**:
Two records for the same **application** that disagree about **status**.
_Avoid_: Duplicate

**Unassigned**:
An **application** with no **hiring manager**; it belongs on the office-manager page, not a manager list.
_Avoid_: Orphan, unowned

**Exact duplicate**:
Two rows identical after whitespace and case normalisation; collapsed to one **application**.
_Avoid_: Duplicate

**Stale export**:
An export whose newest **status date** is more than seven days before the **as-of date**.
_Avoid_: Old file
