"""Scoring and ranking (PRD 8).

A pair's total is the sum of its reasons' points (PL-02). Ranking is competition ranking on
``(blocked, total)`` only; equal keys share a rank and are marked tied (D-007, D-008). The display order
inside a tie is variant id, and nothing else ever breaks one.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from persona_lab.checks import CHECKS, Fact, Reason
from persona_lab.judge import Judge, JudgeReply
from persona_lab.models import Persona, Rubric, Variant


@dataclass(frozen=True)
class PairScore:
    variant: str
    reasons: tuple[Reason, ...]
    total: int
    blocked: bool
    judge_origin: str


@dataclass(frozen=True)
class Ranked:
    variant: str
    rank: int
    tied: bool
    blocked: bool
    total: int


@dataclass(frozen=True)
class PersonaResult:
    persona: Persona
    pairs: tuple[PairScore, ...]
    ranking: tuple[Ranked, ...]
    not_scored: tuple[str, ...]


def judge_reason(reply: JudgeReply, rubric: Rubric) -> Reason:
    weight = rubric.weights.judge_per_point
    detail = f"Judge rating {reply.rating} of 5 ({reply.origin}): {reply.rationale}"
    sources = tuple(sorted([reply.source, f"{rubric.path}#weights.judge_per_point"]))
    data: dict[str, Fact] = {"rating": reply.rating, "origin": reply.origin}
    return Reason("judge", weight * reply.rating, weight * 5, detail, sources, data)


def score_pair(variant: Variant, persona: Persona, rubric: Rubric, judge: Judge) -> PairScore:
    reply = judge(persona, variant)
    reasons = (*(check(variant, persona, rubric) for _, check in CHECKS), judge_reason(reply, rubric))
    blocked = any(r.data.get("blocks") is True for r in reasons)
    return PairScore(variant.id, reasons, sum(r.points for r in reasons), blocked, reply.origin)


def rank(pairs: list[PairScore]) -> tuple[Ranked, ...]:
    """Competition ranking on (blocked, total): 1, 2, 2, 4. Ties are shown in variant id order."""
    key = {p.variant: (p.blocked, -p.total) for p in pairs}
    counts = Counter(key.values())
    keys = sorted(key.values())
    out = [
        Ranked(p.variant, keys.index(key[p.variant]) + 1, counts[key[p.variant]] > 1, p.blocked, p.total)
        for p in pairs
    ]
    return tuple(sorted(out, key=lambda r: (r.rank, r.variant)))


def score_persona(persona: Persona, variants: list[Variant], rubric: Rubric, judge: Judge) -> PersonaResult:
    ordered = sorted(variants, key=lambda v: v.id)
    pairs = [score_pair(v, persona, rubric, judge) for v in ordered if v.channel in persona.channels]
    not_scored = tuple(v.id for v in ordered if v.channel not in persona.channels)
    return PersonaResult(persona, tuple(pairs), rank(pairs), not_scored)


def score_all(
    personas: list[Persona], variants: list[Variant], rubric: Rubric, judge: Judge
) -> tuple[PersonaResult, ...]:
    return tuple(score_persona(p, variants, rubric, judge) for p in sorted(personas, key=lambda p: p.id))
