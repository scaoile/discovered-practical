# Reuse is a config file, not a framework

There is one engine and an optional `config.json`. The config can change status names, thresholds, reasons, actions, terminal flags, column aliases, default date order, output title, and an optional job-to-manager mapping. This customer's values are the built-in defaults. There is no plugin system, server, scheduler, multi-tenant mode, or per-customer code fork.

**Considered Options**: hard-coding this customer and copying the file for each of the other 200, which makes fixes multiply; building a workflow engine, which is more machinery than a weekly CSV justifies.

**Consequences**: customers whose pipeline concepts differ fundamentally from status-plus-age need code changes. The config is the seam that covers vocabulary, policy, columns, routing and branding, not the whole domain.
