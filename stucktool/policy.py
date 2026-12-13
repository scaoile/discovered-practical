"""Stuck policy stage (ADR-0003; T01 defines the seam, later stages fill it in).

Policy is data-driven through ``ReportConfig.statuses``.  Unknown statuses are
exceptions, not guesses, and ``Rejected`` is terminal.
"""

from .model import ReportConfig, StuckAssessment


def assess_status(
    status: str, days_in_status: int, config: ReportConfig
) -> StuckAssessment:
    """Return the stuck verdict, reason and action for one status."""

    raise NotImplementedError("policy.assess_status is a T01 scaffold stub")
