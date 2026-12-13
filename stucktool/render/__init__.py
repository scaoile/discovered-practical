"""Page-rendering stages.

The renderers are split by page family so T06 can work on manager and index
pages independently.  All candidate text is escaped in the shell module before
it reaches HTML (ADR-0004).
"""

from typing import List

from ..model import RenderedPage, ReportConfig, ReportModel
from . import index, manager, shell, unassigned


def render_pages(
    report: ReportModel, config: ReportConfig
) -> List[RenderedPage]:
    """Render index, manager pages and the unassigned page."""

    raise NotImplementedError("render.render_pages is a T01 scaffold stub")


__all__ = ["render_pages", "index", "manager", "shell", "unassigned"]
