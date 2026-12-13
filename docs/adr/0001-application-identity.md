# Application identity and duplicate handling

One row is one **application**. Identity is case-insensitive email plus normalised job title; when email is blank, identity falls back to normalised candidate name plus job title and the row is reported as name-matched. Exact duplicate rows are collapsed. The same person on different jobs stays separate. If the same key appears with different statuses, the tool does not choose a status: it reports a **conflict** for a human.

**Considered Options**: latest status date wins, which would hide Tara Reyes's `Offer Sent` behind a later `New candidate` row and Rosa Lopez's `Interview Scheduled` behind a later `New candidate` row; no deduplication, which double-counts exact duplicates.

**Consequences**: conflicts require human review; name-matched rows are less certain than email-matched rows and must say so.
