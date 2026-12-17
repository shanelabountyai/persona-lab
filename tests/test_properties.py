"""Property tests for the text primitives and the point formulas (PRD 5 and 6)."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from persona_lab.checks import objection_points, reading_points
from persona_lab.text import length, matches, tokens

WORD = st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789", min_size=1, max_size=8)
WORDS = st.lists(WORD, max_size=6)
SEPARATOR = st.sampled_from([" ", ", ", "-", ". ", " — ", "! "])


@given(st.text())
def test_tokens_have_no_whitespace_or_underscore(text: str) -> None:
    for token in tokens(text):
        assert token and not any(ch.isspace() for ch in token) and "_" not in token


@given(WORDS, SEPARATOR)
def test_tokens_ignore_case_and_separators(words: list[str], sep: str) -> None:
    assert tokens(sep.join(words).upper()) == tuple(words)


@given(WORDS, st.lists(WORD, min_size=1, max_size=3), WORDS, SEPARATOR)
def test_a_term_matches_any_text_made_from_its_tokens(
    before: list[str], term: list[str], after: list[str], sep: str
) -> None:
    text = sep.join([*before, *term, *after])
    assert matches(" ".join(term), tokens(text))


@given(WORD, WORD)
def test_a_term_never_matches_inside_a_longer_token(word: str, suffix: str) -> None:
    assert not matches(word, tokens(word + suffix))


@given(st.text(), st.text(alphabet=" \t\n", max_size=4), st.text(alphabet=" \t\n", max_size=4))
def test_length_ignores_surrounding_whitespace(text: str, left: str, right: str) -> None:
    assert length(left + text + right) == length(text)


@given(st.integers(0, 40), st.integers(0, 20), st.integers(0, 50), st.integers(0, 20))
def test_reading_points_are_bounded_and_never_rise_with_grade(
    grade: int, maximum: int, weight: int, step: int
) -> None:
    points = reading_points(grade, maximum, weight, step)
    assert 0 <= points <= weight
    assert reading_points(grade + 1, maximum, weight, step) <= points


@given(st.integers(1, 10).flatmap(lambda total: st.tuples(st.integers(0, total), st.just(total))),
       st.integers(0, 50))  # fmt: skip
def test_objection_points_are_the_floor_and_never_fall_with_coverage(
    pair: tuple[int, int], weight: int
) -> None:
    covered, total = pair
    points = objection_points(covered, total, weight)
    assert points * total <= weight * covered < (points + 1) * total
    if covered < total:
        assert objection_points(covered + 1, total, weight) >= points
