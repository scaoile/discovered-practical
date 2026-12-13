"""Command-line wrapper around ``stucktool.run`` (ADR-0005)."""

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import List, Optional

from .model import DateOrder, RunRequest
from .pipeline import run

MINIMUM_PYTHON = (3, 9)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stuck",
        description="Turn a Discovered applicant export into one stuck-candidate list per hiring manager.",
    )
    parser.add_argument("csv", type=Path, help="Path to the applicant export")
    parser.add_argument(
        "--as-of",
        dest="as_of",
        help="Date to measure status age against (YYYY-MM-DD); defaults to today",
    )
    parser.add_argument(
        "--out",
        dest="out_dir",
        type=Path,
        default=Path("output"),
        help="Output directory (default: output/)",
    )
    parser.add_argument(
        "--date-order",
        dest="date_order",
        choices=[order.value for order in DateOrder],
        default=DateOrder.AUTO.value,
        help="How to read numeric slash dates (default: auto)",
    )
    parser.add_argument(
        "--config",
        dest="config_path",
        type=Path,
        help="Optional JSON config file (T10 seam)",
    )
    return parser


def _parse_as_of(raw: Optional[str]) -> Optional[date]:
    if raw is None:
        return None
    return date.fromisoformat(raw)


def main(argv: Optional[List[str]] = None) -> int:
    if sys.version_info < MINIMUM_PYTHON:
        sys.stderr.write(
            "Python {0}.{1} or newer is required; this is Python {2}.{3}.\n".format(
                MINIMUM_PYTHON[0],
                MINIMUM_PYTHON[1],
                sys.version_info[0],
                sys.version_info[1],
            )
        )
        return 1

    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        as_of = _parse_as_of(args.as_of)
    except ValueError:
        parser.error("--as-of must be a date in YYYY-MM-DD form")

    request = RunRequest(
        input_path=args.csv,
        out_dir=args.out_dir,
        as_of=as_of,
        date_order=DateOrder(args.date_order),
        config_path=args.config_path,
    )

    try:
        outcome = run(request)
    except NotImplementedError as exc:
        sys.stderr.write("This stage is not implemented yet: {0}\n".format(exc))
        return 1
    except OSError as exc:
        sys.stderr.write("Could not run the report: {0}\n".format(exc))
        return 1

    if outcome.message:
        print(outcome.message)
    if outcome.error:
        sys.stderr.write(outcome.error + "\n")
    return outcome.exit_code
