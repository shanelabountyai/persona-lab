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
    assert result.output == (
        f"{STATEMENT}\n3 personas, 5 variants, rubric valid.\n"
        "Judge prompt valid, 5 judge responses, 6 synthetic labels.\n"
    )


def test_check_exits_2_naming_file_and_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    shutil.copy(ROOT / "fixtures/invalid/persona-reading-too-high.yaml", tmp_path)
    result = runner.invoke(app, ["check", "--personas", str(tmp_path)])
    assert result.exit_code == 2
    assert result.stdout.startswith(STATEMENT)
    assert "persona-reading-too-high.yaml: reading_level_max: " in result.stderr


@pytest.mark.parametrize(
    ("option", "bad", "key"),
    [
        ("--responses", "fixtures/invalid/judge-rating-too-high.yaml", "responses.0.rating: "),
        ("--responses", "fixtures/invalid/judge-unknown-persona.yaml", "responses.0.persona: "),
        ("--responses", "fixtures/invalid/judge-duplicate-pair.yaml", ""),
        (
            "--labels",
            "fixtures/invalid/labels-unknown-variant.yaml",
            "labels.0.variant: unknown variant 'Z9'",
        ),
        ("--labels", "fixtures/invalid/labels-rating-as-string.yaml", ""),
        ("--prompt", "fixtures/invalid/prompt-unknown-placeholder.txt", "(file): unknown placeholder"),
    ],
)
def test_check_fails_wherever_score_fails_on_judge_and_label_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, option: str, bad: str, key: str
) -> None:
    """Five-lens item 3: ``check`` used to exit 0 on these while ``score`` exited 2 (PRD 10, PL-09)."""
    monkeypatch.chdir(ROOT)
    checked = runner.invoke(app, ["check", option, bad])
    scored = runner.invoke(app, ["score", "--out", str(tmp_path / "r.json"), option, bad])
    assert checked.exit_code == 2, checked.output
    assert scored.exit_code == 2, scored.output
    assert checked.stdout.startswith(STATEMENT)
    assert f"{bad}: {key}" in checked.stderr
    assert checked.stderr == scored.stderr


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


def test_out_that_is_a_directory_exits_2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Five-lens item 10: ``--out <dir>`` used to exit 1 with ``IsADirectoryError``."""
    monkeypatch.chdir(ROOT)
    result = runner.invoke(app, ["score", "--out", str(tmp_path)])
    assert result.exit_code == 2 and "is a directory" in result.stderr
    result = runner.invoke(app, ["report", "--results", "examples/results.json", "--out", str(tmp_path)])
    assert result.exit_code == 2 and "is a directory" in result.stderr


def test_a_yml_persona_is_refused_not_ignored(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Five-lens item 10: a ``*.yml`` persona used to be skipped silently (``check`` exit 0, 2 personas)."""
    monkeypatch.chdir(ROOT)
    for f in sorted((ROOT / "fixtures/personas").glob("*.yaml")):
        shutil.copy(f, tmp_path)
    first = sorted(tmp_path.glob("*.yaml"))[0]
    first.rename(first.with_suffix(".yml"))
    result = runner.invoke(app, ["check", "--personas", str(tmp_path)])
    assert result.exit_code == 2
    assert f"{first.stem}.yml: rename to .yaml" in result.stderr


def test_an_unhashable_yaml_key_exits_2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Five-lens item 10: ``? [a, b]`` as a key used to exit 1 with ``TypeError``."""
    monkeypatch.chdir(ROOT)
    bad = tmp_path / "rubric.yaml"
    bad.write_text("? [a, b]\n: 1\n", encoding="utf-8")
    result = runner.invoke(app, ["check", "--rubric", str(bad)])
    assert result.exit_code == 2
    assert "rubric.yaml: (file): not valid YAML" in result.stderr
