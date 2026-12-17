"""Calibration (PRD 9): the fake judge against synthetic labels.

Template replies are excluded and counted (D-010). Agreement is ``k of n`` plus ``floor(100*k/n)``; with
``n = 0`` there is no percentage. The labels and the fixture replies share an author, so agreement shows only
that the two files agree with each other, not that the judge matches real reviewers.
"""

from __future__ import annotations

from dataclasses import dataclass

from persona_lab.judge import Judge, Origin
from persona_lab.models import LabelFile, Persona, Variant

SYNTHETIC = "synthetic labels only"
CAVEAT = (
    "Synthetic labels only. The labels and the fixture judge responses were written by the same author, so "
    "agreement shows only that the two files are consistent with each other. It is not evidence that the "
    "judge matches real reviewers."
)
NO_PAIRS = "no comparable pairs"


@dataclass(frozen=True)
class CalibrationPair:
    persona: str
    variant: str
    label: int
    judge: int
    origin: Origin


@dataclass(frozen=True)
class Agreement:
    k: int
    n: int

    @property
    def percent(self) -> int | None:
        return None if self.n == 0 else 100 * self.k // self.n

    def __str__(self) -> str:
        return NO_PAIRS if self.n == 0 else f"{self.k} of {self.n} ({self.percent}%)"


@dataclass(frozen=True)
class Calibration:
    labeller: str
    pairs: tuple[CalibrationPair, ...]
    excluded: int
    n: int
    exact: Agreement
    within_one: Agreement


def summarise(labeller: str, pairs: list[CalibrationPair]) -> Calibration:
    ordered = tuple(sorted(pairs, key=lambda p: (p.persona, p.variant)))
    used = [p for p in ordered if p.origin == "fixture"]
    n = len(used)
    exact = sum(1 for p in used if p.judge == p.label)
    near = sum(1 for p in used if abs(p.judge - p.label) <= 1)
    return Calibration(labeller, ordered, len(ordered) - n, n, Agreement(exact, n), Agreement(near, n))


def calibrate(
    labels: LabelFile, personas: list[Persona], variants: list[Variant], judge: Judge
) -> Calibration:
    by_persona, by_variant = {p.id: p for p in personas}, {v.id: v for v in variants}
    pairs = []
    for label in labels.labels:
        reply = judge(by_persona[label.persona], by_variant[label.variant])
        pairs.append(CalibrationPair(label.persona, label.variant, label.rating, reply.rating, reply.origin))
    return summarise(labels.labeller, pairs)


def lines(result: Calibration) -> list[str]:
    """The terminal summary. Every line set starts with the synthetic-labels caveat (PL-08)."""
    return [
        f"Calibration ({SYNTHETIC}; labeller: {result.labeller}).",
        CAVEAT,
        f"{len(result.pairs)} labels; {result.excluded} excluded (template judge reply); n = {result.n}.",
        f"Exact agreement: {result.exact}.",
        f"Within one: {result.within_one}.",
    ]
