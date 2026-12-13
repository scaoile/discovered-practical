# Dates are parsed strictly, and contradictions stop the run

Accepted status-date forms are `YYYY-MM-DD`, `D Mon YYYY`, `M/D/YYYY`, and the unambiguous year-first variant `YYYY/MM/DD`. Slash order is inferred when a component over 12 proves it. If the file contains both month-first and day-first evidence, the run stops before writing output and lists every offending row number and raw value. Passing `--date-order mdy` or `--date-order dmy` resolves the contradiction by parsing every numeric slash date in that order; rows that are impossible under the chosen order become row exceptions instead of stopping the run. When no evidence exists, the default is month-first with a warning.

Near-ISO forms other than `YYYY/MM/DD` — notably `YYYY.MM.DD`, `YYYYMMDD`, ISO timestamps, and two-digit years — are not guessed. They become row exceptions with the raw value. `2026/11/12` is accepted because a four-digit leading year cannot be confused with a day/month order; it is not counted as slash-order evidence.

**Considered Options**: a permissive date parser, which silently shifts ages by months when it guesses wrong; skipping unparseable rows, which hides a whole week's candidates; accepting every near-ISO variant, which creates an open-ended parsing surface.

**Consequences**: some real exports will need `--date-order`; unsupported variants fail visibly rather than quietly.
