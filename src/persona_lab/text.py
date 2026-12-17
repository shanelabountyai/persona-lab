"""Text primitives (PRD 5). Pure functions over a string; no state, no locale."""

from __future__ import annotations

import re

_TOKEN = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
_SENTENCE_END = re.compile(r"[.!?]+(?=\s|$)")


def tokens(text: str) -> tuple[str, ...]:
    """Lowercased word tokens. A curly apostrophe counts as a straight one; punctuation and hyphens split."""
    return tuple(_TOKEN.findall(text.replace("’", "'").lower()))


def matches(term: str, text_tokens: tuple[str, ...]) -> bool:
    """True when the term's tokens appear as a contiguous run in ``text_tokens``. Whole tokens only."""
    wanted = tokens(term)
    n = len(wanted)
    if n == 0:
        return False
    return any(text_tokens[i : i + n] == wanted for i in range(len(text_tokens) - n + 1))


def length(text: str) -> int:
    """Unicode code points after stripping leading and trailing whitespace."""
    return len(text.strip())


def sentences(text: str) -> int:
    """Runs of ``.``, ``!`` or ``?`` followed by whitespace or the end; at least 1."""
    return max(1, len(_SENTENCE_END.findall(text)))


def letters(text_tokens: tuple[str, ...]) -> int:
    """Characters in the tokens, apostrophes not counted."""
    return sum(len(t.replace("'", "")) for t in text_tokens)
