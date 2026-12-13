"""summary.json stage (T08 owns the implementation).

Produce the ``schema_version: 1`` object described in ADR-0007.  Run-level
warnings and row exceptions belong here, not on manager pages.
"""

from .model import ReportConfig, ReportModel, Summary


def build_summary(report: ReportModel, config: ReportConfig) -> Summary:
    """Build the machine-readable summary from a completed report model."""

    raise NotImplementedError("summary.build_summary is a T01 scaffold stub")
