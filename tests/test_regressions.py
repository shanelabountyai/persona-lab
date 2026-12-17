"""Five-lens item 8: tests that fail if a real regression lands (D-029).

Each test here was written against a mutant that the suite before it let through: claim blocking and per-term
substantiation end to end, blank evidence and the one-match-per-spelling rule. The reading-level boundary test
pins behaviour only: its mutant (`<=` to `<`) gives the same points, so no test can catch it.
Every input is invented. Synthetic personas are not real customers.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from persona_lab.checks import _found, claims, reading_points
from persona_lab.load import load_rubric, load_variants
from persona_lab.text import tokens

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
runner = CliRunner()


def _score_with_e1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str, evidence: dict[str, str]
) -> Any:
    """Score the real fixtures with variant E1's text and substantiation replaced; return the results JSON."""
    from persona_lab.cli import app

    shutil.copytree(FIXTURES, tmp_path / "fixtures", ignore=shutil.ignore_patterns("cases"))
    path = tmp_path / "fixtures" / "variants" / "spring-email.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    [e1] = [v for v in doc["variants"] if v["id"] == "E1"]
    e1["text"] = text
    e1["substantiation"] = evidence
    path.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["score", "--out", "out/results.json"])
    assert result.exit_code == 0, result.output
    return json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))


def _e1(results: Any) -> list[tuple[str, dict[str, Any], dict[str, Any], list[dict[str, Any]]]]:
    """For each persona that scores E1: (persona id, E1's claims reason, E1's ranking row, the ranking)."""
    out = []
    for persona in results["personas"]:
        pairs = {p["variant"]: p for p in persona["pairs"]}
        if "E1" not in pairs:
            continue
        reason = next(r for r in pairs["E1"]["reasons"] if r["check"] == "claims")
        row = next(r for r in persona["ranking"] if r["variant"] == "E1")
        out.append((persona["id"], reason, row, persona["ranking"]))
    return out


@pytest.mark.parametrize(
    ("evidence", "unsubstantiated"),
    [
        ({}, ["fastest", "proven"]),
        ({"fastest": "Invented benchmark note, synthetic."}, ["proven"]),
        ({"fastest": "Invented benchmark note.", "proven": "   "}, ["proven"]),
    ],
    ids=["none", "one-of-two", "blank-evidence"],
)
def test_an_unsubstantiated_claim_blocks_the_variant_end_to_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, evidence: dict[str, str], unsubstantiated: list[str]
) -> None:
    """Through ``score``: any claim term without non-blank evidence blocks E1 for every persona that sees it,
    and a blocked variant ranks below every unblocked one (D-007)."""
    rows = _e1(_score_with_e1(tmp_path, monkeypatch, "The fastest, proven forecast", evidence))
    assert len(rows) == 3
    for persona, reason, row, ranking in rows:
        assert reason["points"] == 0, persona
        assert reason["data"]["unsubstantiated"] == unsubstantiated, persona
        assert reason["data"]["blocks"] is True and row["blocked"] is True, persona
        unblocked = [r["rank"] for r in ranking if not r["blocked"]]
        assert unblocked and max(unblocked) < row["rank"], persona


def test_every_claim_substantiated_does_not_block(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    evidence = {"fastest": "Invented benchmark note.", "proven": "Invented pilot note."}
    rows = _e1(_score_with_e1(tmp_path, monkeypatch, "The fastest, proven forecast", evidence))
    for persona, reason, row, _ in rows:
        assert reason["points"] == reason["max_points"], persona
        assert reason["data"]["substantiated"] == ["fastest", "proven"], persona
        assert reason["data"]["blocks"] is False and row["blocked"] is False, persona


def test_substantiation_is_per_term_not_per_variant() -> None:
    """Evidence for one claim term never covers another (a mutant that blocked only when no evidence existed
    at all survived the suite before this test)."""
    rubric = load_rubric(FIXTURES / "rubric.yaml")
    [e1] = [v for v in load_variants(FIXTURES / "variants") if v.id == "E1"]
    variant = e1.model_copy(update={"text": "Proven to cut waste", "substantiation": {"proven": "Invented."}})
    reason = claims(variant, variant_persona(), rubric)
    assert reason.data["unsubstantiated"] == ("cut waste",)
    assert reason.data["substantiated"] == ("proven",)
    assert reason.points == 0 and reason.data["blocks"] is True


def variant_persona() -> Any:
    from persona_lab.load import load_personas

    return next(p for p in load_personas(FIXTURES / "personas") if p.id == "cafe-owner")


def test_reading_points_at_the_boundary() -> None:
    """A grade equal to the persona's maximum earns full points; one over loses one step."""
    assert reading_points(8, 8, 15, 5) == 15
    assert reading_points(9, 8, 15, 5) == 10
    assert reading_points(7, 8, 15, 5) == 15


def test_a_term_listed_in_two_spellings_matches_once() -> None:
    """``_found`` counts a term once however it is spelled in the rubric (its docstring's promise)."""
    assert _found(["proven", "Proven", "PROVEN"], tokens("Proven results")) == ("proven",)
    assert _found(["number one", "Number  One"], tokens("The number one choice")) == ("number one",)
