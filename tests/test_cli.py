from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from persona_lab import __version__
from persona_lab.cli import STATEMENT, app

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
