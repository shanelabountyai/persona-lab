from __future__ import annotations

from typer.testing import CliRunner

from persona_lab import __version__
from persona_lab.cli import STATEMENT, app

runner = CliRunner()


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
