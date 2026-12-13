"""Application identity stage (T04 owns the implementation).

Key applications by normalised email + job, fall back to name + job when the
email is blank, collapse exact duplicates, and surface conflicts and potential
duplicates instead of guessing.
"""

from .model import DateParseResult, IdentityResult, ReportConfig


def reconcile(parsed: DateParseResult, config: ReportConfig) -> IdentityResult:
    """Turn dated rows into applications, duplicates, conflicts and exceptions."""

    raise NotImplementedError("identity.reconcile is a T01 scaffold stub")
