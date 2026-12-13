"""Built-in defaults for the single engine (ADR-0003, ADR-0008).

The customer's values live here.  T10 will add the optional JSON config file;
until then ``load_config`` is the seam and the defaults are the whole story.
"""

from pathlib import Path
from typing import Dict, Optional, Tuple

from .model import DateOrder, ReportConfig, StatusPolicy

DEFAULT_STATUSES: Dict[str, StatusPolicy] = {
    "New candidate": StatusPolicy(
        name="New candidate",
        threshold_days=2,
        reason_template="New applicant; no contact recorded for {days} days",
        action="Review and contact, or reject",
    ),
    "Send Assessment": StatusPolicy(
        name="Send Assessment",
        threshold_days=2,
        reason_template="Assessment not sent for {days} days",
        action="Send the assessment, or reject",
    ),
    "Assessment Completed": StatusPolicy(
        name="Assessment Completed",
        threshold_days=2,
        reason_template="Assessment finished {days} days ago; no call recorded",
        action="Call to book an interview, or reject",
    ),
    "Interview Requested": StatusPolicy(
        name="Interview Requested",
        threshold_days=3,
        reason_template="Interview requested {days} days ago; not booked",
        action="Send booking link / call to schedule",
    ),
    "Interview Scheduled": StatusPolicy(
        name="Interview Scheduled",
        threshold_days=7,
        reason_template="Interview booked {days} days ago; no outcome recorded",
        action="Confirm it happened and record the outcome",
    ),
    "Offer Sent": StatusPolicy(
        name="Offer Sent",
        threshold_days=7,
        reason_template="Offer sent {days} days ago; no response recorded",
        action="Chase the decision / confirm start date",
    ),
    "Rejected": StatusPolicy(
        name="Rejected",
        threshold_days=None,
        reason_template="",
        action="",
        terminal=True,
    ),
}

DEFAULT_COLUMN_ALIASES: Dict[str, Tuple[str, ...]] = {
    "candidate_name": ("Candidate Name",),
    "email": ("Email",),
    "job_title": ("Job Title",),
    "hiring_manager": ("Hiring Manager",),
    "status": ("Status",),
    "status_date": ("Status Date",),
    "assessment_score": ("Assessment Score",),
}

DEFAULT_REQUIRED_COLUMNS: Tuple[str, ...] = (
    "Candidate Name",
    "Job Title",
    "Status",
    "Status Date",
)

DEFAULT_OPTIONAL_COLUMNS: Tuple[str, ...] = (
    "Email",
    "Hiring Manager",
    "Assessment Score",
)

DEFAULT_CONFIG = ReportConfig(
    title="Weekly stuck-candidate report",
    statuses=DEFAULT_STATUSES,
    column_aliases=DEFAULT_COLUMN_ALIASES,
    required_columns=DEFAULT_REQUIRED_COLUMNS,
    optional_columns=DEFAULT_OPTIONAL_COLUMNS,
    default_date_order=DateOrder.MDY,
    stale_after_days=7,
    job_manager_map={},
)


def load_config(path: Optional[Path]) -> ReportConfig:
    """Return the effective config.

    T10 owns reading and validating ``config.json``.  Until that stage lands,
    asking for a config file is an explicit unimplemented feature rather than
    a silent fallback to defaults.
    """

    if path is None:
        return DEFAULT_CONFIG
    raise NotImplementedError("config.load_config is a T01 scaffold stub")
