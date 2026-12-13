# Manager lists are static HTML, not .eml drafts

Each hiring manager gets a self-contained HTML page; the office manager gets `index.html` and, when needed, `unassigned.html`. Content styling is inline so the table survives pasting into an email. A "Copy for email" button copies the rendered table as rich HTML, and a `mailto:` link pre-fills the subject with no recipient. Print rules live in a small `<style>` block; there are no external assets, fonts or libraries.

`.eml` drafts were rejected because draft behaviour varies across Outlook versions, webmail and OS mail clients, and a draft cannot be reviewed in the same way as a page. HTML plus copy works across clients and lets the office manager check the list before sending. The trade-off is one extra paste step.

**Considered Options**: `.eml` drafts (fewer steps, less reliable); a single combined HTML page (simpler, but easy to send the wrong manager's list); plain-text lists (reliable, unreadable at this width).

**Consequences**: clipboard behaviour needs testing in the browsers the office actually uses; the `mailto:` link can carry a subject but not a formatted body; the office manager must open a local file and paste.
