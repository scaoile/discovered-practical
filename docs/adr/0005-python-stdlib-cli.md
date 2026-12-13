# Python 3.9 standard-library CLI

The tool is a Python 3.9+ command-line program using only the standard library, launched by `run.bat` on Windows and `run.sh` elsewhere. It checks the interpreter version at startup and exits with a plain-English message rather than a syntax error. There are no package installs and no network calls.

**Considered Options**: a browser-only app, which is harder to test, automate and diff across runs; Node, which offers no stronger fit for CSV, email and file output.

**Consequences**: the evaluator's machine needs Python 3.9 or newer. The code cannot use `match`, `X | Y` type syntax, or other 3.10+ features.
