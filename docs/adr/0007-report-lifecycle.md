# A zero-stuck run is a successful, evidenced result

A readable file with applicant rows and no stuck candidates exits `0` and writes an index that states how many applications were checked and that the run is complete. A header-only file also exits `0`, but says there were no applicant rows. An unreadable, empty, structurally invalid, or wholly unusable file exits `1` and writes nothing. Manager pages contain no run diagnostics; run-level counts, warnings and assumptions live on `index.html` and in `summary.json`, which carries `schema_version: 1`. A manager page may carry a separate "Needs checking" appendix of candidate rows that could not be measured; that is candidate data, not a run diagnostic.

Output is built in a temporary directory and moved into the output directory file by file, with the manifest written last, rather than replacing a directory wholesale. Manager filenames are ASCII slugs with deterministic numeric suffixes on collision; `index`, `unassigned`, and `summary` are reserved. The manifest lets the next successful run remove only files the tool generated previously. Manager pages sort their stuck rows by days in status descending, then candidate name; the index sorts managers alphabetically with Unassigned last.

**Considered Options**: treating zero stuck as an error or an empty page, which makes success indistinguishable from failure; swapping the whole output directory, which is unreliable on Windows and can lose unrelated files; putting diagnostics on manager pages, which makes them unsafe to send.

**Consequences**: monitoring must trust the exit code and the index, not the absence of output; a failure during the final move can leave a partial update, which must be reported with the files already replaced.
