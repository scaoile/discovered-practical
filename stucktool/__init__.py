"""The stuck-candidate report engine.

Public entry point::

    from stucktool import RunRequest, run

    outcome = run(RunRequest(input_path=Path("export.csv")))
"""

from .model import (
    Application,
    ApplicationKey,
    Classification,
    Conflict,
    DateFormat,
    DateOrder,
    DuplicateGroup,
    ExceptionKind,
    ExceptionRecord,
    IdentityBasis,
    ManagerReport,
    ReportConfig,
    ReportModel,
    RunCounts,
    RunOutcome,
    RunRequest,
    StatusPolicy,
    Summary,
    Warning,
    WarningCode,
)
from .pipeline import PipelineStages, run

__all__ = [
    "Application",
    "ApplicationKey",
    "Classification",
    "Conflict",
    "DateFormat",
    "DateOrder",
    "DuplicateGroup",
    "ExceptionKind",
    "ExceptionRecord",
    "IdentityBasis",
    "ManagerReport",
    "PipelineStages",
    "ReportConfig",
    "ReportModel",
    "RunCounts",
    "RunOutcome",
    "RunRequest",
    "StatusPolicy",
    "Summary",
    "Warning",
    "WarningCode",
    "run",
]
