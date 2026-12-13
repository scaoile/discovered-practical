# Stuck policy is tiered around the weekly run

An **application** is **stuck** when its non-terminal **status age** is at or above that status's threshold: 2 days for `New candidate`, `Send Assessment` and `Assessment Completed`; 3 days for `Interview Requested`; 7 days for `Interview Scheduled` and `Offer Sent`; `Rejected` is terminal. Unknown statuses are **exceptions**, not guessed. Thresholds are configurable. Outputs display **days in status**, not a score.

The tiering is deliberately a superset of the customer's literal "more than a week" rule: it catches every application the literal rule catches, plus catches the two named pain points up to a week earlier. With a Monday-only run, a flat 7-day rule would not show someone who finished an assessment on Tuesday until 13 days later.

**Considered Options**: one 7-day threshold for every status, which delays "finished assessment, nobody called" to the second weekly run; business-day thresholds, which complicate "days in status" and differ by holiday calendar.

**Consequences**: more rows appear than a literal reading produces, so the report and README must state the tiered rule and why. `Interview Scheduled` can produce a false positive when an interview is booked more than a week ahead; the suggested action is "confirm", not "chase".
