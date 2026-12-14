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


def table(head: Sequence[str], rows: Sequence[Sequence[str]], caption: str, cols: Sequence[str] = ()) -> str:
    """Cells are already-rendered HTML (built from ``esc``, ``num`` and ``code``), so they are not escaped.

    ``cols`` gives each column a CSS class (``""`` for none), set on its header and every cell. The table sits
    in its own scroll box, so a wide one scrolls there instead of widening the page.
    """

    def cls(i: int) -> str:
        return f' class="{cols[i]}"' if i < len(cols) and cols[i] else ""

    th = "".join(f'<th scope="col"{cls(i)}>{esc(h)}</th>' for i, h in enumerate(head))
    body = "".join(
        "<tr>" + "".join(f"<td{cls(i)}>{cell}</td>" for i, cell in enumerate(row)) + "</tr>" for row in rows
    )
    return (
        f'<div class="scroll"><table><caption>{esc(caption)}</caption><thead><tr>{th}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
    )
