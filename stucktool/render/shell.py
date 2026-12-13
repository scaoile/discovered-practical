"""Shared page shell, escaping and copy/print controls (T06).

Content styles are inline; the only ``<style>`` block holds print rules.  There
are no external fonts, scripts, images or links.
"""

from ..model import ReportConfig


def escape(value: str) -> str:
    """HTML-escape untrusted candidate data before it reaches a page."""

    raise NotImplementedError("render.shell.escape is a T01 scaffold stub")


def page_shell(title: str, body: str, config: ReportConfig) -> str:
    """Wrap page content in the self-contained HTML shell."""

    raise NotImplementedError("render.shell.page_shell is a T01 scaffold stub")
