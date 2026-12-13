"""CSV ingestion stage (T02 owns the implementation).

Read the file, decode it with the utf-8-sig -> cp1252 fallback, map headers to
canonical column names, reject header collisions and missing required columns
and return ``RawRow`` objects.  No report logic belongs here.
"""

from .model import IngestResult, ReportConfig, RunRequest


def ingest(request: RunRequest, config: ReportConfig) -> IngestResult:
    """Read ``request.input_path`` into canonical rows."""

    raise NotImplementedError("ingestion.ingest is a T01 scaffold stub")
