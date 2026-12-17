"""Acceptance criteria over the scored fixtures: PL-02, PL-04, PL-05, PL-06, PL-07 and PL-08."""

from __future__ import annotations

import json
import socket
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from typer.testing import CliRunner

from persona_lab import STATEMENT
from persona_lab.calibration import SYNTHETIC
from persona_lab.cli import app
from persona_lab.scoring import PairScore, rank
from tests.test_determinism import BASELINE

ROOT = Path(__file__).resolve().parent.parent
RESULTS: dict[str, Any] = json.loads(BASELINE)
runner = CliRunner()


def _pairs() -> list[dict[str, Any]]:
    return [pair for persona in RESULTS["personas"] for pair in persona["pairs"]]


def test_pl02_every_total_is_the_sum_of_its_reasons_and_every_reason_has_a_source() -> None:
    pairs = _pairs()
    assert len(pairs) == 14  # cafe-owner E1-E4; finance-lead and ops-manager E1-E4 and L1
    for pair in pairs:
        assert pair["total"] == sum(r["points"] for r in pair["reasons"]), pair["variant"]
        assert [r["check"] for r in pair["reasons"]] == [
            "reading", "length", "banned", "claims", "disclaimer", "jargon_clear", "vocabulary", "objections",
            "judge",
        ]  # fmt: skip
        for reason in pair["reasons"]:
            assert reason["sources"], (pair["variant"], reason["check"])
            assert reason["sources"] == sorted(reason["sources"])
            assert 0 <= reason["points"] <= reason["max_points"]


def _floats(value: object, path: str = "$") -> list[str]:
    if isinstance(value, float):
        return [path]
    if isinstance(value, dict):
        return [f for k, v in value.items() for f in _floats(v, f"{path}.{k}")]
    if isinstance(value, list):
        return [f for i, v in enumerate(value) for f in _floats(v, f"{path}[{i}]")]
    return []


def test_pl05_no_float_anywhere_in_the_results_json() -> None:
    assert _floats(RESULTS) == []


def test_pl07_statement_in_json() -> None:
    assert RESULTS["statement"] == STATEMENT
    assert "Synthetic personas are not real customers." in RESULTS["statement"]


def test_pl08_calibration_is_labelled_synthetic_in_json_and_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    assert RESULTS["calibration"]["label"] == SYNTHETIC == "synthetic labels only"
    assert RESULTS["calibration"]["caveat"].startswith("Synthetic labels only.")
    monkeypatch.chdir(ROOT)
    result = runner.invoke(app, ["calibrate"])
    assert result.exit_code == 0, result.output
    assert result.output.startswith(STATEMENT)
    assert "synthetic labels only" in result.output


@given(st.lists(st.tuples(st.booleans(), st.integers(0, 100)), max_size=8))
def test_pl06_ties_share_a_rank_and_nothing_else_breaks_them(keys: list[tuple[bool, int]]) -> None:
    pairs = [PairScore(f"V{i}", (), total, blocked, "fixture") for i, (blocked, total) in enumerate(keys)]
    ranked = rank(pairs)
    by_id = {r.variant: r for r in ranked}
    for p in pairs:
        key = (p.blocked, -p.total)
        better = sum(1 for q in pairs if (q.blocked, -q.total) < key)
        same = sum(1 for q in pairs if (q.blocked, -q.total) == key)
        assert by_id[p.variant].rank == better + 1  # competition ranking (D-008)
        assert by_id[p.variant].tied == (same > 1)
    # Display order inside a tie is the variant id and nothing else.
    assert [(r.rank, r.variant) for r in ranked] == sorted((r.rank, r.variant) for r in ranked)
    # Every unblocked variant ranks above every blocked one (D-007).
    if any(not r.blocked for r in ranked) and any(r.blocked for r in ranked):
        assert max(r.rank for r in ranked if not r.blocked) < min(r.rank for r in ranked if r.blocked)


def test_pl04_every_command_runs_with_sockets_disabled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("persona-lab tried to open a socket")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.chdir(ROOT)
    results, page = tmp_path / "r.json", tmp_path / "r.html"
    for args in (
        ["version"],
        ["check"],
        ["calibrate"],
        ["score", "--out", str(results)],
        ["report", "--results", str(results), "--out", str(page)],
    ):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, (args, result.output, result.exception)
    assert page.exists()
    # Every command in the CLI ran above; a new command must be added to this test.
    assert sorted(c.name or (c.callback.__name__ if c.callback else "") for c in app.registered_commands) == [
        "calibrate",
        "check",
        "report",
        "score",
        "version",
    ]
