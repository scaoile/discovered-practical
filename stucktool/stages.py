"""Stage interfaces shared by the pipeline and the implementation tickets.

Each protocol is the contract for one ADR-described stage.  The matching
module exposes a plain function with the same call signature, and
``PipelineStages`` lets tests replace any stage with a fake.
"""

from datetime import date, datetime
from typing import List, Protocol

from .model import (
    DateOrder,
    DateParseResult,
    IdentityResult,
    IngestResult,
    OutputResult,
    RenderedPage,
    ReportConfig,
    ReportModel,
    RunRequest,
    StuckAssessment,
    Summary,
)


class IngestStage(Protocol):
    """Read the CSV, decode it and map headers (T02)."""

    def __call__(self, request: RunRequest, config: ReportConfig) -> IngestResult:
        ...


class DateStage(Protocol):
    """Parse status dates and resolve slash order (T03)."""

    def __call__(
        self, ingested: IngestResult, as_of: date, date_order: DateOrder
    ) -> DateParseResult:
        ...


class IdentityStage(Protocol):
    """Collapse duplicates and reconcile application identity (T04)."""

    def __call__(
        self, parsed: DateParseResult, config: ReportConfig
    ) -> IdentityResult:
        ...


class PolicyStage(Protocol):
    """Apply one status's stuck threshold, reason and action (ADR-0003)."""

    def __call__(
        self, status: str, days_in_status: int, config: ReportConfig
    ) -> StuckAssessment:
        ...


class ReportStage(Protocol):
    """Classify, route and count the reconciled applications (T05, T08)."""

    def __call__(
        self,
        identity: IdentityResult,
        parsed: DateParseResult,
        request: RunRequest,
        config: ReportConfig,
        as_of: date,
        generated_at: datetime,
    ) -> ReportModel:
        ...


class RenderStage(Protocol):
    """Render index, manager and unassigned pages (T06)."""

    def __call__(
        self, report: ReportModel, config: ReportConfig
    ) -> List[RenderedPage]:
        ...


class SummaryStage(Protocol):
    """Render the schema_version 1 summary object (T08)."""

    def __call__(self, report: ReportModel, config: ReportConfig) -> Summary:
        ...


class OutputStage(Protocol):
    """Build in a temp directory and move generated files into place (T07)."""

    def __call__(
        self,
        pages: List[RenderedPage],
        summary: Summary,
        request: RunRequest,
        config: ReportConfig,
    ) -> OutputResult:
        ...
