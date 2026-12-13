"""Index page renderer (T08, visual work by T06).

The index is the office manager's run-level view: input, as-of date, counts,
warnings, exceptions, per-manager links, the stuck definition and next step.
"""

from ..model import RenderedPage, ReportConfig, ReportModel


def render_index_page(report: ReportModel, config: ReportConfig) -> RenderedPage:
    """Render the run index."""

    raise NotImplementedError("render.index.render_index_page is a T01 scaffold stub")
