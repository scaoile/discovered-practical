"""Output lifecycle stage (T07 owns the implementation).

Build pages in a temporary directory, move them into the stable output
directory file by file, write the manifest last, and remove only previously
generated files that this run no longer produces.
"""

from typing import List

from .model import (
    OutputResult,
    RenderedPage,
    ReportConfig,
    RunRequest,
    Summary,
)


def write_output(
    pages: List[RenderedPage],
    summary: Summary,
    request: RunRequest,
    config: ReportConfig,
) -> OutputResult:
    """Write the rendered pages and summary.json safely into the output dir."""

    raise NotImplementedError("lifecycle.write_output is a T01 scaffold stub")
