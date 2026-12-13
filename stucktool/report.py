"""Report classification and routing stage (T05 and T08 own the details).

Build the report model from reconciled applications: apply the stuck policy,
route unassigned applications, separate needs-checking rows, count every row
exactly once and assemble per-manager groups.
"""

from datetime import date, datetime

from .model import (
    DateParseResult,
    IdentityResult,
    ReportConfig,
    ReportModel,
    RunRequest,
)


def build_report(
    identity: IdentityResult,
    parsed: DateParseResult,
    request: RunRequest,
    config: ReportConfig,
    as_of: date,
    generated_at: datetime,
) -> ReportModel:
    """Classify applications and build the renderable report model."""

    raise NotImplementedError("report.build_report is a T01 scaffold stub")
