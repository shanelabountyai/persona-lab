"""PL-03 and E-36: the same inputs give byte-identical JSON, whatever order they arrive in.

Input hashes are of raw file bytes (D-013), so reordering entries *inside* a file changes that file's hash
and nothing else. These tests cover both: presentation order (in memory and on disk) gives identical bytes,
and reordering inside files changes only the ``inputs`` block.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml
from hypothesis import given, settings
from hypothesis import strategies as st
from typer.testing import CliRunner

from persona_lab.calibration import calibrate
from persona_lab.canonical import dumps, file_hashes, results_json
from persona_lab.cli import app
from persona_lab.judge import FakeJudge
from persona_lab.load import load_judge, load_labels, load_personas, load_prompt, load_rubric, load_variants
from persona_lab.models import JudgeResponse, Label, Persona, Variant
from persona_lab.scoring import score_all

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
PERSONAS = load_personas(FIXTURES / "personas")
VARIANTS = load_variants(FIXTURES / "variants")
RUBRIC = load_rubric(FIXTURES / "rubric.yaml")
PROMPT = load_prompt(FIXTURES / "judge" / "prompt.txt")
RESPONSES = load_judge(FIXTURES / "judge" / "responses.yaml", PERSONAS, VARIANTS)
LABELS = load_labels(FIXTURES / "calibration" / "labels.yaml", PERSONAS, VARIANTS)
INPUTS = file_hashes([*FIXTURES.joinpath("personas").glob("*.yaml"), FIXTURES / "rubric.yaml"])


def build(
    personas: list[Persona], variants: list[Variant], responses: list[JudgeResponse], labels: list[Label]
) -> str:
    judge_file = RESPONSES.model_copy(update={"responses": responses})
    label_file = LABELS.model_copy(update={"labels": labels})
    judge = FakeJudge(PROMPT, judge_file)
    results = score_all(personas, variants, RUBRIC, judge)
    return dumps(results_json(results, calibrate(label_file, personas, variants, judge), judge_file, INPUTS))


BASELINE = build(PERSONAS, VARIANTS, list(RESPONSES.responses), list(LABELS.labels))


def shuffled_json_is_identical() -> bool:
    """E-36: every input list reversed gives the same bytes."""
    return build(PERSONAS[::-1], VARIANTS[::-1], RESPONSES.responses[::-1], LABELS.labels[::-1]) == BASELINE


@settings(max_examples=50, deadline=None)
@given(
    st.permutations(PERSONAS),
    st.permutations(VARIANTS),
    st.permutations(RESPONSES.responses),
    st.permutations(LABELS.labels),
)
def test_pl03_any_input_order_gives_byte_identical_json(
    personas: list[Persona], variants: list[Variant], responses: list[JudgeResponse], labels: list[Label]
) -> None:
    assert build(personas, variants, responses, labels) == BASELINE


def _copy_fixtures(dest: Path, reverse: bool) -> None:
    """Copy the inputs file by file, in one order or the other (directory order is creation order)."""
    files = sorted(p for p in FIXTURES.rglob("*") if p.is_file() and "cases" not in p.parts)
    for src in reversed(files) if reverse else files:
        target = dest / "fixtures" / src.relative_to(FIXTURES)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, target)


def _score(cwd: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.chdir(cwd)
    result = CliRunner().invoke(app, ["score", "--out", "out/results.json"])
    assert result.exit_code == 0, result.output
    return (cwd / "out" / "results.json").read_text(encoding="utf-8")


def test_pl03_file_creation_order_gives_byte_identical_json(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _copy_fixtures(tmp_path, reverse=False)
    first = _score(tmp_path, monkeypatch)
    shutil.rmtree(tmp_path / "fixtures")
    shutil.rmtree(tmp_path / "out")
    _copy_fixtures(tmp_path, reverse=True)
    assert _score(tmp_path, monkeypatch) == first


def _reverse_list(path: Path, key: str) -> None:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    doc[key] = doc[key][::-1]
    path.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")


def test_pl03_reordering_inside_files_changes_only_the_input_hashes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _copy_fixtures(tmp_path, reverse=False)
    before = json.loads(_score(tmp_path, monkeypatch))
    _reverse_list(tmp_path / "fixtures/variants/spring-email.yaml", "variants")
    _reverse_list(tmp_path / "fixtures/judge/responses.yaml", "responses")
    _reverse_list(tmp_path / "fixtures/calibration/labels.yaml", "labels")
    after = json.loads(_score(tmp_path, monkeypatch))
    assert before.pop("inputs") != after.pop("inputs")
    assert before == after


def test_e36_golden_helper() -> None:
    assert shuffled_json_is_identical()
