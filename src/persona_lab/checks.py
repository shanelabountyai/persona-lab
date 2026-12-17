"""Rubric checks (PRD 6). Pure functions of a variant, a persona and the rubric.

Every check returns one :class:`Reason`: its points, the most it could give, a sentence saying why, the
``<file>#<key>`` sources it read, and the facts behind the points (``data``) for tests and the report.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from persona_lab.models import Persona, Rubric, Variant
from persona_lab.text import length as text_length
from persona_lab.text import letters, matches, sentences, tokens

Fact = int | bool | str | tuple[str, ...]


@dataclass(frozen=True)
class Reason:
    check: str
    points: int
    max_points: int
    detail: str
    sources: tuple[str, ...]
    data: Mapping[str, Fact]


def _reason(
    check: str, points: int, max_points: int, detail: str, sources: list[str], **data: Fact
) -> Reason:
    return Reason(check, points, max_points, detail, tuple(sorted(sources)), data)


def _found(terms: list[str], text_tokens: tuple[str, ...]) -> tuple[str, ...]:
    """Terms that match, in list order, each counted once however it is spelled."""
    seen: set[tuple[str, ...]] = set()
    out: list[str] = []
    for term in terms:
        key = tokens(term)
        if key not in seen and matches(term, text_tokens):
            seen.add(key)
            out.append(term)
    return tuple(out)


def _listed(terms: tuple[str, ...]) -> str:
    return ", ".join(repr(t) for t in terms)


def ari(text: str) -> tuple[int, int, int, int, int]:
    """``(c, w, s, n, grade)``: ARI in integer arithmetic (PRD 6.1). The text must have a word."""
    toks = tokens(text)
    c, w, s = letters(toks), len(toks), sentences(text)
    n = 471 * c * s + 50 * w * w - 2143 * w * s
    return c, w, s, n, max(0, -((-n) // (100 * w * s)))


def reading_points(grade: int, maximum: int, weight: int, step: int) -> int:
    return weight if grade <= maximum else max(0, weight - step * (grade - maximum))


def objection_points(covered: int, total: int, weight: int) -> int:
    return weight * covered // total


def reading(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    c, w, s, n, grade = ari(variant.text)
    weights, maximum = rubric.weights, persona.reading_level_max
    points = reading_points(grade, maximum, weights.reading, weights.reading_step)
    if grade <= maximum:
        detail = f"ARI grade {grade}, within this persona's maximum of {maximum}."
    else:
        detail = (
            f"ARI grade {grade}, {grade - maximum} over this persona's maximum of {maximum}; "
            f"{weights.reading_step} points off per grade over."
        )
    sources = [
        f"{persona.path}#reading_level_max",
        f"{rubric.path}#weights.reading",
        f"{rubric.path}#weights.reading_step",
        f"{variant.ref}.text",
    ]
    return _reason("reading", points, weights.reading, detail, sources, c=c, w=w, s=s, n=n, grade=grade)


def length(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    n, limit = text_length(variant.text), rubric.limits.for_channel(variant.channel)
    ok = n <= limit
    detail = f"{n} characters; the {variant.channel} limit is {limit}" + ("." if ok else ", so it is over.")
    sources = [
        f"{rubric.path}#limits.{variant.channel}",
        f"{rubric.path}#weights.length",
        f"{variant.ref}.text",
    ]
    weight = rubric.weights.length
    return _reason("length", weight if ok else 0, weight, detail, sources, length=n, limit=limit)


def banned(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    found = _found(rubric.banned_terms, tokens(variant.text))
    detail = f"Banned term(s) {_listed(found)}; the variant is blocked." if found else "No banned term."
    sources = [f"{rubric.path}#banned_terms", f"{rubric.path}#weights.banned", f"{variant.ref}.text"]
    weight = rubric.weights.banned
    return _reason(
        "banned", 0 if found else weight, weight, detail, sources, matched=found, blocks=bool(found)
    )


def claims(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    present = _found(rubric.claim_terms, tokens(variant.text))
    backed = {tokens(term) for term, evidence in variant.substantiation.items() if evidence.strip()}
    unsubstantiated = tuple(t for t in present if tokens(t) not in backed)
    substantiated = tuple(t for t in present if tokens(t) in backed)
    if unsubstantiated:
        detail = f"Claim term(s) {_listed(unsubstantiated)} with no substantiation; the variant is blocked."
    elif substantiated:
        detail = f"Claim term(s) {_listed(substantiated)}, each with substantiation."
    else:
        detail = "No claim term."
    sources = [
        f"{rubric.path}#claim_terms",
        f"{rubric.path}#weights.claims",
        f"{variant.ref}.substantiation",
        f"{variant.ref}.text",
    ]
    weight = rubric.weights.claims
    return _reason(
        "claims",
        0 if unsubstantiated else weight,
        weight,
        detail,
        sources,
        unsubstantiated=unsubstantiated,
        substantiated=substantiated,
        blocks=bool(unsubstantiated),
    )


def disclaimer(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    text_tokens, footer = tokens(variant.text), tokens(variant.disclaimer or "")
    required = tuple(d.id for d in rubric.disclaimers if any(matches(t, text_tokens) for t in d.triggers))
    missing = tuple(d.id for d in rubric.disclaimers if d.id in required and not matches(d.text, footer))
    if missing:
        detail = f"Required disclaimer(s) {_listed(missing)} missing."
    elif required:
        detail = f"Required disclaimer(s) {_listed(required)} present."
    else:
        detail = "No disclaimer required."
    sources = [f"{rubric.path}#disclaimers", f"{rubric.path}#weights.disclaimer", f"{variant.ref}.disclaimer",
               f"{variant.ref}.text"]  # fmt: skip
    weight = rubric.weights.disclaimer
    return _reason(
        "disclaimer", 0 if missing else weight, weight, detail, sources, required=required, missing=missing
    )


def jargon_clear(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    familiar = {tokens(term) for term in persona.vocabulary}
    unfamiliar = tuple(t for t in _found(rubric.jargon, tokens(variant.text)) if tokens(t) not in familiar)
    detail = (
        f"Jargon this persona does not use: {_listed(unfamiliar)}."
        if unfamiliar
        else "No jargon outside this persona's vocabulary."
    )
    sources = [f"{rubric.path}#jargon", f"{persona.path}#vocabulary", f"{rubric.path}#weights.jargon_clear",
               f"{variant.ref}.text"]  # fmt: skip
    weight = rubric.weights.jargon_clear
    return _reason(
        "jargon_clear", 0 if unfamiliar else weight, weight, detail, sources, unfamiliar=unfamiliar
    )


def vocabulary(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    hits = _found(persona.vocabulary, tokens(variant.text))
    detail = f"Uses this persona's words: {_listed(hits)}." if hits else "Uses none of this persona's words."
    sources = [f"{persona.path}#vocabulary", f"{rubric.path}#weights.vocabulary", f"{variant.ref}.text"]
    weight = rubric.weights.vocabulary
    return _reason("vocabulary", weight if hits else 0, weight, detail, sources, hits=hits)


def objections(variant: Variant, persona: Persona, rubric: Rubric) -> Reason:
    text_tokens = tokens(variant.text)
    covered = tuple(o.id for o in persona.objections if any(matches(k, text_tokens) for k in o.keywords))
    total, weight = len(persona.objections), rubric.weights.objections
    points = objection_points(len(covered), total, weight)
    named = f": {_listed(covered)}" if covered else ""
    detail = f"Covers {len(covered)} of {total} objections{named}; {weight} x {len(covered)} // {total}."
    sources = [f"{persona.path}#objections", f"{rubric.path}#weights.objections", f"{variant.ref}.text"]
    return _reason("objections", points, weight, detail, sources, covered=covered, total=total)


Check = Callable[[Variant, Persona, Rubric], Reason]

#: The rubric checks in reason order (PRD 8). The judge reason follows them from Phase 2.
CHECKS: tuple[tuple[str, Check], ...] = (
    ("reading", reading),
    ("length", length),
    ("banned", banned),
    ("claims", claims),
    ("disclaimer", disclaimer),
    ("jargon_clear", jargon_clear),
    ("vocabulary", vocabulary),
    ("objections", objections),
)
