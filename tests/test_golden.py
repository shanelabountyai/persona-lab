"""Golden cases E-01 to E-36 (PRD 12), transcribed by hand into fixtures/cases/. Expected values are never
edited to make a test pass (CLAUDE.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from persona_lab.calibration import calibrate
from persona_lab.checks import CHECKS
from persona_lab.errors import InputError
from persona_lab.judge import FakeJudge
from persona_lab.load import (
    load_judge,
    load_labels,
    load_personas,
    load_prompt,
    load_rubric,
    load_variants,
    read_yaml,
)
from persona_lab.models import JudgeFile, LabelFile, Variant
from persona_lab.scoring import judge_reason, score_pair, score_persona
from persona_lab.text import matches, tokens
from tests.test_determinism import shuffled_json_is_identical

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
CASES = sorted((FIXTURES / "cases").glob("E-*.yaml"))
PERSONA_LIST = load_personas(FIXTURES / "personas")
PERSONAS = {p.id: p for p in PERSONA_LIST}
VARIANTS = load_variants(FIXTURES / "variants")
RUBRIC = load_rubric(FIXTURES / "rubric.yaml")
PROMPT = load_prompt(FIXTURES / "judge" / "prompt.txt")
RESPONSES = load_judge(FIXTURES / "judge" / "responses.yaml", PERSONA_LIST, VARIANTS)
LABELS = load_labels(FIXTURES / "calibration" / "labels.yaml", PERSONA_LIST, VARIANTS)
CHECK = dict(CHECKS)


def _doc(path: Path) -> dict[str, Any]:
    doc = read_yaml(path)
    assert isinstance(doc, dict)
    return doc


def test_every_worked_example_has_a_case_file() -> None:
    ids = {_doc(p)["id"] for p in CASES}
    assert {f"E-{i:02d}" for i in range(1, 37)} <= ids
    assert all(_doc(p)["id"] == p.stem for p in CASES)


def _actual(case: dict[str, Any], where: str) -> dict[str, Any]:
    check = case["check"]
    if check == "tokens":
        return {"tokens": list(tokens(case["text"]))}
    if check == "match":
        return {"match": matches(case["term"], tokens(case["text"]))}
    if check == "judge_file":
        try:
            load_judge(ROOT / case["file"], PERSONA_LIST, VARIANTS)
        except InputError as exc:
            return {"error_key": exc.key}
        return {"error_key": None}
    if check == "determinism":
        return {"identical": shuffled_json_is_identical()}
    responses = RESPONSES
    if "responses" in case:
        responses = JudgeFile.model_validate(
            {"model": "case", "source": where, "responses": case["responses"]}
        )
    judge = FakeJudge(PROMPT, responses)
    persona = PERSONAS[case.get("persona", "cafe-owner")]
    if check == "rank":
        result = score_persona(persona, VARIANTS, RUBRIC, judge)
        ranking = [[r.rank, r.variant, r.total, r.tied, r.blocked] for r in result.ranking]
        return {"ranking": ranking, "not_scored": list(result.not_scored)}
    if check == "calibrate":
        labels = LABELS
        if "labels" in case:
            labels = LabelFile.model_validate({"labeller": "case", "labels": case["labels"]})
        c = calibrate(labels, PERSONA_LIST, VARIANTS, judge)
        return {
            "pairs": [[p.persona, p.variant, p.judge, p.label, p.origin] for p in c.pairs],
            "excluded": c.excluded,
            "n": c.n,
            "exact": str(c.exact),
            "exact_percent": c.exact.percent,
            "within_one": str(c.within_one),
            "within_one_percent": c.within_one.percent,
        }
    variant = Variant.model_validate({"id": "X", "channel": "email", **case["variant"]})
    variant._ref = f"{where}.variant"
    if check == "judge":
        reply = judge(persona, variant)
        reason = judge_reason(reply, RUBRIC)
        return {"points": reason.points, "rating": reply.rating, "origin": reply.origin,
                "rationale": reply.rationale}  # fmt: skip
    if check == "score":
        pair = score_pair(variant, persona, RUBRIC, judge)
        return {"points": [r.points for r in pair.reasons], "total": pair.total, "blocked": pair.blocked}
    reason = CHECK[check](variant, persona, RUBRIC)
    facts = {k: list(v) if isinstance(v, tuple) else v for k, v in reason.data.items()}
    return {"points": reason.points, **facts}


@pytest.mark.parametrize("path", CASES, ids=[p.stem for p in CASES])
def test_golden_case(path: Path) -> None:
    doc = _doc(path)
    assert doc["cases"], path.name
    for i, case in enumerate(doc["cases"]):
        where = f"{path.name}#cases.{i}"
        actual = _actual(case, where)
        for key, expected in case["expect"].items():
            assert key in actual, f"{where}: no {key!r} in {sorted(actual)}"
            assert actual[key] == expected, f"{where}: {key} is {actual[key]!r}, PRD says {expected!r}"
