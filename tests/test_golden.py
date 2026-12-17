"""Golden cases E-01 to E-23 (PRD 12), transcribed by hand into fixtures/cases/. Expected values are never
edited to make a test pass (CLAUDE.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from persona_lab.checks import CHECKS
from persona_lab.load import load_personas, load_rubric, read_yaml
from persona_lab.models import Variant
from persona_lab.text import matches, tokens

ROOT = Path(__file__).resolve().parent.parent
CASES = sorted((ROOT / "fixtures" / "cases").glob("E-*.yaml"))
PERSONAS = {p.id: p for p in load_personas(ROOT / "fixtures" / "personas")}
RUBRIC = load_rubric(ROOT / "fixtures" / "rubric.yaml")
CHECK = dict(CHECKS)


def _doc(path: Path) -> dict[str, Any]:
    doc = read_yaml(path)
    assert isinstance(doc, dict)
    return doc


def test_every_phase_1_example_has_a_case_file() -> None:
    ids = {_doc(p)["id"] for p in CASES}
    assert {f"E-{i:02d}" for i in range(1, 24)} <= ids
    assert all(_doc(p)["id"] == p.stem for p in CASES)


def _actual(case: dict[str, Any], where: str) -> dict[str, Any]:
    check = case["check"]
    if check == "tokens":
        return {"tokens": list(tokens(case["text"]))}
    if check == "match":
        return {"match": matches(case["term"], tokens(case["text"]))}
    variant = Variant.model_validate({"id": "X", "channel": "email", **case["variant"]})
    variant._ref = f"{where}.variant"
    reason = CHECK[check](variant, PERSONAS[case.get("persona", "cafe-owner")], RUBRIC)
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
