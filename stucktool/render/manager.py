"""Manager page renderer (T06).

A manager page carries the stuck table, the "Needs checking" appendix and the
send/print controls.  It must never carry run diagnostics, counts or warnings
(ADR-0007).
"""

from ..model import ManagerReport, RenderedPage, ReportConfig


def render_manager_page(
    manager: ManagerReport, config: ReportConfig
) -> RenderedPage:
    """Render one hiring manager's sendable page."""

    raise NotImplementedError("render.manager.render_manager_page is a T01 scaffold stub")
