from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from persona_lab import STATEMENT, __version__
from persona_lab.cli import app

runner = CliRunner()
ROOT = Path(__file__).resolve().parent.parent


def test_version_prints_version_and_statement() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0, result.output
    assert result.output == f"persona-lab {__version__}\n{STATEMENT}\n"


def test_statement_says_personas_are_not_real_customers() -> None:
    assert "Synthetic personas are not real customers." in STATEMENT
    assert "not a substitute for testing with real people" in STATEMENT


def test_no_arguments_shows_help() -> None:
    result = runner.invoke(app, [])
    assert "version" in result.output
    assert "Synthetic personas" in result.output


def test_unknown_command_exits_2() -> None:
    assert runner.invoke(app, ["no-such-command"]).exit_code == 2


def test_check_accepts_the_shipped_fixtures(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    result = runner.invoke(app, ["check"])
    assert result.exit_code == 0, result.output
    assert result.output == f"{STATEMENT}\n3 personas, 5 variants, rubric valid.\n"


def test_check_exits_2_naming_file_and_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    shutil.copy(ROOT / "fixtures/invalid/persona-reading-too-high.yaml", tmp_path)
    result = runner.invoke(app, ["check", "--personas", str(tmp_path)])
    assert result.exit_code == 2
    assert result.stdout.startswith(STATEMENT)
    assert "persona-reading-too-high.yaml: reading_level_max: " in result.stderr


def test_score_writes_json_and_prints_rankings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    out = tmp_path / "results.json"
    result = runner.invoke(app, ["score", "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert result.output.startswith(f"{STATEMENT}\n")
    assert "cafe-owner: 1 E1 (75); 2 E2 (70, tied); 2 E3 (70, tied); 4 E4 (60, blocked); not scored: L1" in (
        result.output
    )
    text = out.read_text(encoding="utf-8")
    assert text.endswith("}\n") and '\n  "calibration": {' in text


def test_e27_score_exits_2_on_a_bad_judge_rating_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(ROOT)
    out = tmp_path / "results.json"
    bad = "fixtures/invalid/judge-rating-too-high.yaml"
    result = runner.invoke(app, ["score", "--out", str(out), "--responses", bad])
    assert result.exit_code == 2
    assert f"{bad}: responses.0.rating: " in result.stderr
    assert not out.exists()


def test_calibrate_exits_2_on_unknown_label_variant(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    bad = "fixtures/invalid/labels-unknown-variant.yaml"
    result = runner.invoke(app, ["calibrate", "--labels", bad])
    assert result.exit_code == 2
    assert f"{bad}: labels.0.variant: unknown variant 'Z9'" in result.stderr
