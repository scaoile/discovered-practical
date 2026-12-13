"""Shared domain model for the stuck-candidate report.

Every pipeline stage speaks in the terms defined here.  The vocabulary comes
from GLOSSARY.md and the shape follows docs/adr/0001-0008.  This module holds
data only: it does not read files, parse dates, apply policy or render HTML.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple


class DateOrder(str, Enum):
    """How numeric slash dates are interpreted (ADR-0006)."""

    AUTO = "auto"
    MDY = "mdy"
    DMY = "dmy"


class DateFormat(str, Enum):
    """Accepted status-date forms (ADR-0006)."""

    ISO = "iso"
    DAY_MON_YEAR = "d_mon_yyyy"
    MONTH_FIRST_SLASH = "m/d/yyyy"
    YEAR_FIRST_SLASH = "yyyy/mm/dd"
    BLANK = "blank"
    UNSUPPORTED = "unsupported"


class IdentityBasis(str, Enum):
    """What an application was keyed by (ADR-0001)."""

    EMAIL = "email"
    NAME = "name"


class Classification(str, Enum):
    """Every input row ends up in exactly one of these buckets."""

    STUCK = "stuck"
    NOT_STUCK = "not_stuck"
    EXACT_DUPLICATE = "exact_duplicate"
    CONFLICT = "conflict"
    EXCEPTION = "exception"


class ExceptionKind(str, Enum):
    """Why a row could not be classified silently."""

    MISSING_NAME_AND_EMAIL = "missing_name_and_email"
    MISSING_JOB = "missing_job"
    MISSING_STATUS = "missing_status"
    MISSING_STATUS_DATE = "missing_status_date"
    UNKNOWN_STATUS = "unknown_status"
    FUTURE_DATE = "future_date"
    UNPARSEABLE_DATE = "unparseable_date"
    IMPOSSIBLE_DATE_ORDER = "impossible_date_order"
    SLASH_ORDER_CONTRADICTION = "slash_order_contradiction"
    MISSING_REQUIRED_COLUMN = "missing_required_column"
    DUPLICATE_HEADER = "duplicate_header"
    UNREADABLE_FILE = "unreadable_file"
    UNUSABLE_FILE = "unusable_file"


class WarningCode(str, Enum):
    """Run-level warnings; these live on index.html and summary.json."""

    NON_UTF8_ENCODING = "non_utf8_encoding"
    CP1252_REPLACEMENT = "cp1252_replacement"
    STALE_EXPORT = "stale_export"
    DEFAULT_DATE_ORDER = "default_date_order"
    POSSIBLE_DUPLICATE = "possible_duplicate"
    SLUG_COLLISION = "slug_collision"
    EXTRA_COLUMNS = "extra_columns"
    JOB_MANAGER_MAP = "job_manager_map"


class PageKind(str, Enum):
    """The three page families described in ADR-0004 and ADR-0007."""

    INDEX = "index"
    MANAGER = "manager"
    UNASSIGNED = "unassigned"


@dataclass(frozen=True)
class RunRequest:
    """What the caller asked for, before defaults are resolved."""

    input_path: Path
    out_dir: Path = Path("output")
    as_of: Optional[date] = None
    date_order: DateOrder = DateOrder.AUTO
    config_path: Optional[Path] = None


@dataclass(frozen=True)
class StatusPolicy:
    """One status's stuck rule and suggested action (ADR-0003)."""

    name: str
    threshold_days: Optional[int]
    reason_template: str
    action: str
    terminal: bool = False


@dataclass(frozen=True)
class ReportConfig:
    """The single engine's configurable vocabulary and policy (ADR-0008)."""

    title: str = "Weekly stuck-candidate report"
    statuses: Mapping[str, StatusPolicy] = field(default_factory=dict)
    column_aliases: Mapping[str, Tuple[str, ...]] = field(default_factory=dict)
    required_columns: Tuple[str, ...] = ()
    optional_columns: Tuple[str, ...] = ()
    default_date_order: DateOrder = DateOrder.MDY
    stale_after_days: int = 7
    job_manager_map: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Warning:
    """A run-level warning for index.html and summary.json."""

    code: WarningCode
    message: str

    def to_dict(self) -> Dict[str, str]:
        return {"code": self.code.value, "message": self.message}


@dataclass(frozen=True)
class RawRow:
    """One data row after header mapping and before date parsing."""

    line_number: int
    candidate_name: str = ""
    email: str = ""
    job_title: str = ""
    hiring_manager: str = ""
    status: str = ""
    status_date: str = ""
    assessment_score: str = ""
    extra: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SourceInfo:
    """Facts about the input file that the index reports (ADR-0007, D10)."""

    path: Path
    encoding: str
    used_bom: bool
    used_replacement: bool
    columns_found: Tuple[str, ...] = ()
    columns_missing: Tuple[str, ...] = ()
    extra_columns: Tuple[str, ...] = ()


@dataclass
class IngestResult:
    """Output of the ingestion stage (T02 owns the real behaviour)."""

    source: SourceInfo
    rows: List[RawRow] = field(default_factory=list)
    warnings: List[Warning] = field(default_factory=list)


@dataclass(frozen=True)
class ParsedDate:
    """A raw status-date value and what the date stage made of it."""

    raw: str
    value: Optional[date]
    format: DateFormat
    order_evidence: Optional[DateOrder] = None
    error: Optional[str] = None


@dataclass(frozen=True)
class DatedRow:
    """A raw row paired with its parsed status date."""

    row: RawRow
    status_date: ParsedDate


@dataclass(frozen=True)
class DateOrderEvidence:
    """One value that proves the slash order for the whole file."""

    line_number: int
    raw_value: str
    proved_order: DateOrder


@dataclass(frozen=True)
class SlashOrderContradiction:
    """Both month-first and day-first evidence, which stops the run."""

    month_first: Tuple[DateOrderEvidence, ...]
    day_first: Tuple[DateOrderEvidence, ...]


@dataclass
class DateParseResult:
    """Output of the date stage (T03 owns the real behaviour)."""

    rows: List[DatedRow] = field(default_factory=list)
    format_counts: Mapping[DateFormat, int] = field(default_factory=dict)
    newest_status_date: Optional[date] = None
    contradiction: Optional[SlashOrderContradiction] = None
    warnings: List[Warning] = field(default_factory=list)


@dataclass(frozen=True)
class ApplicationKey:
    """Email + job, or name + job when email is blank (ADR-0001)."""

    basis: IdentityBasis
    identity: str
    job: str


@dataclass(frozen=True)
class ApplicationRecord:
    """One source row that belongs to an application."""

    row: RawRow
    status_date: ParsedDate
    name_matched: bool = False
    missing_name: bool = False


@dataclass(frozen=True)
class DuplicateGroup:
    """Rows that are identical after normalisation and collapsed to one."""

    key: ApplicationKey
    records: Tuple[ApplicationRecord, ...]


@dataclass(frozen=True)
class Conflict:
    """Same application key with different statuses; both records are shown."""

    key: ApplicationKey
    records: Tuple[ApplicationRecord, ...]


@dataclass(frozen=True)
class PotentialDuplicate:
    """A name-matched row that also matches an email row on name + job."""

    name_matched_line: int
    email_matched_line: int
    candidate_name: str
    job_title: str


@dataclass(frozen=True)
class ExceptionRecord:
    """A row the tool refuses to classify silently (ADR-0007)."""

    kind: ExceptionKind
    line_number: int
    message: str
    raw_value: str = ""
    hiring_manager: str = ""
    candidate_name: str = ""
    job_title: str = ""
    status: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "kind": self.kind.value,
            "line_number": self.line_number,
            "message": self.message,
            "raw_value": self.raw_value,
            "hiring_manager": self.hiring_manager,
            "candidate_name": self.candidate_name,
            "job_title": self.job_title,
            "status": self.status,
        }


@dataclass(frozen=True)
class StuckAssessment:
    """The policy stage's verdict for one application (ADR-0003)."""

    stuck: bool
    status: str
    days_in_status: Optional[int]
    threshold_days: Optional[int]
    reason: str
    action: str
    terminal: bool = False


@dataclass
class Application:
    """One candidate's pursuit of one job; the unit managers act on."""

    key: ApplicationKey
    record: ApplicationRecord
    candidate_name: str
    email: str
    job_title: str
    hiring_manager: str
    status: str
    status_date: ParsedDate
    classification: Classification = Classification.NOT_STUCK
    days_in_status: Optional[int] = None
    assessment: Optional[StuckAssessment] = None
    exception_kind: Optional[ExceptionKind] = None

    @property
    def is_unassigned(self) -> bool:
        return not self.hiring_manager.strip()


@dataclass
class IdentityResult:
    """Output of the identity stage (T04 owns the real behaviour)."""

    applications: List[Application] = field(default_factory=list)
    duplicates: List[DuplicateGroup] = field(default_factory=list)
    conflicts: List[Conflict] = field(default_factory=list)
    exceptions: List[ExceptionRecord] = field(default_factory=list)
    potential_duplicates: List[PotentialDuplicate] = field(default_factory=list)
    warnings: List[Warning] = field(default_factory=list)


@dataclass
class ManagerReport:
    """The rows routed to one manager page (or the unassigned page)."""

    name: str
    slug: str
    page: str = ""
    applications: List[Application] = field(default_factory=list)
    stuck: List[Application] = field(default_factory=list)
    needs_checking: List[Application] = field(default_factory=list)
    not_stuck: List[Application] = field(default_factory=list)


@dataclass
class RunCounts:
    """The run-level counts shown on index.html and in summary.json."""

    rows_read: int = 0
    exact_duplicates: int = 0
    unique_rows: int = 0
    conflicts: int = 0
    conflict_rows: int = 0
    applications: int = 0
    stuck: int = 0
    undated: int = 0
    not_stuck: int = 0
    unassigned: int = 0
    unknown_status: int = 0
    future_dates: int = 0
    missing_hiring_manager: int = 0
    missing_status_date: int = 0
    blank_assessment_score: int = 0

    def to_dict(self) -> Dict[str, int]:
        return {
            "rows_read": self.rows_read,
            "exact_duplicates": self.exact_duplicates,
            "unique_rows": self.unique_rows,
            "conflicts": self.conflicts,
            "conflict_rows": self.conflict_rows,
            "applications": self.applications,
            "stuck": self.stuck,
            "undated": self.undated,
            "not_stuck": self.not_stuck,
            "unassigned": self.unassigned,
            "unknown_status": self.unknown_status,
            "future_dates": self.future_dates,
        }


@dataclass
class ReportModel:
    """Everything the renderers and summary need after classification."""

    request: RunRequest
    config: ReportConfig
    as_of: date
    generated_at: datetime
    source: SourceInfo
    counts: RunCounts = field(default_factory=RunCounts)
    applications: List[Application] = field(default_factory=list)
    managers: List[ManagerReport] = field(default_factory=list)
    duplicates: List[DuplicateGroup] = field(default_factory=list)
    conflicts: List[Conflict] = field(default_factory=list)
    exceptions: List[ExceptionRecord] = field(default_factory=list)
    potential_duplicates: List[PotentialDuplicate] = field(default_factory=list)
    date_formats: Mapping[DateFormat, int] = field(default_factory=dict)
    warnings: List[Warning] = field(default_factory=list)


@dataclass(frozen=True)
class RenderedPage:
    """An HTML page ready to be written by the output lifecycle."""

    kind: PageKind
    filename: str
    html: str
    manager_name: Optional[str] = None


@dataclass
class OutputResult:
    """What the output lifecycle actually wrote (ADR-0007)."""

    output_dir: Path
    written: Tuple[Path, ...] = ()
    removed: Tuple[Path, ...] = ()
    manifest: Optional[Path] = None


@dataclass(frozen=True)
class ManagerSummary:
    """One manager's row in summary.json."""

    name: str
    applications: int
    stuck: int
    needs_checking: int
    page: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "applications": self.applications,
            "stuck": self.stuck,
            "needs_checking": self.needs_checking,
            "page": self.page,
        }


@dataclass
class Summary:
    """The machine-readable result.  schema_version 1 is fixed (ADR-0007)."""

    schema_version: int = 1
    as_of: str = ""
    counts: RunCounts = field(default_factory=RunCounts)
    managers: List[ManagerSummary] = field(default_factory=list)
    input: Optional[str] = None
    exceptions: Optional[List[ExceptionRecord]] = None
    warnings: Optional[List[Warning]] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "schema_version": self.schema_version,
            "as_of": self.as_of,
            "counts": self.counts.to_dict(),
            "managers": [manager.to_dict() for manager in self.managers],
        }
        if self.input is not None:
            data["input"] = self.input
        if self.exceptions is not None:
            data["exceptions"] = [exc.to_dict() for exc in self.exceptions]
        if self.warnings is not None:
            data["warnings"] = [warning.to_dict() for warning in self.warnings]
        return data


@dataclass
class RunOutcome:
    """The programmatic result of one run."""

    exit_code: int
    summary: Optional[Summary] = None
    output: Optional[OutputResult] = None
    message: str = ""
    error: Optional[str] = None
