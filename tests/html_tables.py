"""Small standard-library HTML reader used by the golden test.

It extracts tables, visible text and links, which is enough to assert the
generated pages without depending on their exact markup.
"""

from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Dict, List, Optional


def _clean(value: str) -> str:
    return " ".join(value.split())


@dataclass
class Table:
    rows: List[List[str]]

    @property
    def header(self) -> List[str]:
        return self.rows[0] if self.rows else []

    @property
    def body(self) -> List[List[str]]:
        return self.rows[1:]

    def column_index(self, name: str) -> int:
        wanted = name.lower()
        for index, heading in enumerate(self.header):
            if heading.lower() == wanted:
                return index
        for index, heading in enumerate(self.header):
            if wanted in heading.lower():
                return index
        raise KeyError("table has no {0!r} column: {1}".format(name, self.header))


@dataclass
class Document:
    tables: List[Table] = field(default_factory=list)
    text: str = ""
    links: List[str] = field(default_factory=list)

    def table_with(self, required_columns: List[str]) -> Optional[Table]:
        for table in self.tables:
            lowered = [heading.lower() for heading in table.header]
            if all(
                any(column.lower() in heading for heading in lowered)
                for column in required_columns
            ):
                return table
        return None


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: List[Table] = []
        self.text_parts: List[str] = []
        self.links: List[str] = []
        self._table: Optional[List[List[str]]] = None
        self._row: Optional[List[str]] = None
        self._cell: Optional[List[str]] = None

    def handle_starttag(self, tag: str, attrs: List[tuple]) -> None:
        if tag == "table":
            if self._table is None:
                self._table = []
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag == "a":
            for name, value in attrs:
                if name == "href" and value:
                    self.links.append(value)

    def handle_data(self, data: str) -> None:
        self.text_parts.append(data)
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._cell is not None:
            if self._row is not None:
                self._row.append(_clean("".join(self._cell)))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._table is not None and self._row:
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            if self._table:
                self.tables.append(Table(self._table))
            self._table = None


def read(html: str) -> Document:
    parser = _Parser()
    parser.feed(html)
    parser.close()
    return Document(
        tables=parser.tables,
        text=_clean(" ".join(parser.text_parts)),
        links=parser.links,
    )
