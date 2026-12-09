"""Small HTML helpers, after scorebook's pattern (re-written here; persona-lab imports neither sibling).

Every text value goes through ``esc``. ``num`` is the only way a number reaches the page: it carries a
``data-source`` naming where the number came from (PRD 10).
"""

from __future__ import annotations

from collections.abc import Sequence
from html import escape


def esc(value: object) -> str:
    return escape(str(value), quote=True)


def num(value: int, source: str) -> str:
    return f'<span class="num" data-source="{esc(source)}">{value}</span>'


def code(text: object) -> str:
    return f"<code>{esc(text)}</code>"


def table(head: Sequence[str], rows: Sequence[Sequence[str]], caption: str) -> str:
    """Cells are already-rendered HTML (built from ``esc``, ``num`` and ``code``), so they are not escaped."""
    th = "".join(f'<th scope="col">{esc(h)}</th>' for h in head)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return (
        f"<table><caption>{esc(caption)}</caption><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"
    )
