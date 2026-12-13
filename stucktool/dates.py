"""Status-date parsing stage (T03 owns the implementation).

Accept ``YYYY-MM-DD``, ``D Mon YYYY``, ``M/D/YYYY`` and ``YYYY/MM/DD``, infer
slash order, stop on contradictory evidence unless an override is supplied,
and turn unsupported or future dates into row exceptions.
"""

from datetime import date

from .model import DateOrder, DateParseResult, IngestResult


def parse_dates(
    ingested: IngestResult, as_of: date, date_order: DateOrder
) -> DateParseResult:
    """Parse every row's status date and collect format evidence."""

    raise NotImplementedError("dates.parse_dates is a T01 scaffold stub")
