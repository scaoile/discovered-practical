"""Unassigned page renderer (T05 and T06).

The unassigned page behaves like a manager page for applications with no
hiring manager.  Unassigned is routing, not a classification.
"""

from ..model import ManagerReport, RenderedPage, ReportConfig


def render_unassigned_page(
    unassigned: ManagerReport, config: ReportConfig
) -> RenderedPage:
    """Render the office manager's unassigned page."""

    raise NotImplementedError(
        "render.unassigned.render_unassigned_page is a T01 scaffold stub"
    )
