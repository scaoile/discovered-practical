# Status age uses an explicit as-of date

**Status age** is calculated against the run date by default, with `--as-of YYYY-MM-DD` for reproducibility; every output and the run summary print the as-of date. The tool warns when the newest status date is more than seven days older than the as-of date, and treats status dates after the as-of date as **exceptions**. Tests pin 2026-11-30.

**Considered Options**: defaulting to the newest date in the file, which hides stale exports and breaks on a future-dated typo; no override, which makes the weekly report impossible to reproduce.

**Consequences**: running the sample against today's date flags nearly every row as stuck, because the sample is two weeks stale. That is the correct result, not a bug.
