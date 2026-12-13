"""Pipeline orchestration and the programmatic ``run`` entry point.

The stages are injected so tests can replace one without the others.  The
defaults are the stubbed implementations; each ticket fills in its own stage
without changing this wiring (ADR-0005, ADR-0007).
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

from . import dates, identity, ingestion, lifecycle, policy, report, summary
from .config import load_config
from .model import RunOutcome, RunRequest
from .render import render_pages
from .stages import (
    DateStage as DateStageProtocol,
    IdentityStage as IdentityStageProtocol,
    IngestStage as IngestStageProtocol,
    OutputStage as OutputStageProtocol,
    PolicyStage as PolicyStageProtocol,
    RenderStage as RenderStageProtocol,
    ReportStage as ReportStageProtocol,
    SummaryStage as SummaryStageProtocol,
)


@dataclass(frozen=True)
class PipelineStages:
    """The eight ADR-described stages, wired to their default implementations."""

    ingest: IngestStageProtocol = ingestion.ingest
    parse_dates: DateStageProtocol = dates.parse_dates
    reconcile: IdentityStageProtocol = identity.reconcile
    assess_status: PolicyStageProtocol = policy.assess_status
    build_report: ReportStageProtocol = report.build_report
    render_pages: RenderStageProtocol = render_pages
    build_summary: SummaryStageProtocol = summary.build_summary
    write_output: OutputStageProtocol = lifecycle.write_output


def run(
    request: RunRequest, stages: Optional[PipelineStages] = None
) -> RunOutcome:
    """Run the whole report pipeline for one request.

    Returns exit code 0 with a summary and output description on success.
    Domain failures are raised by the stages and turned into exit code 1 by
    the CLI; an unimplemented stage raises ``NotImplementedError``.
    """

    stage_set = stages or PipelineStages()
    config = load_config(request.config_path)
    as_of = request.as_of if request.as_of is not None else date.today()
    generated_at = datetime.now().replace(microsecond=0)

    ingested = stage_set.ingest(request, config)
    parsed = stage_set.parse_dates(ingested, as_of, request.date_order)
    reconciled = stage_set.reconcile(parsed, config)
    report_model = stage_set.build_report(
        reconciled, parsed, request, config, as_of, generated_at
    )
    pages = stage_set.render_pages(report_model, config)
    summary_model = stage_set.build_summary(report_model, config)
    output = stage_set.write_output(pages, summary_model, request, config)

    return RunOutcome(
        exit_code=0,
        summary=summary_model,
        output=output,
        message="Report written to {0}".format(output.output_dir),
    )
