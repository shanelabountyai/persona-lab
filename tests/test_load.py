"""Loaders refuse bad input with the file and key named (PL-09), and accept the shipped fixtures."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

from persona_lab.errors import InputError
from persona_lab.load import (
    load_judge,
    load_labels,
    load_persona,
    load_personas,
    load_prompt,
    load_rubric,
    load_variant_set,
    load_variants,
)

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
INVALID = FIXTURES / "invalid"
PERSONAS = load_personas(FIXTURES / "personas")
VARIANTS = load_variants(FIXTURES / "variants")


def _judge(path: Path) -> object:
    return load_judge(path, PERSONAS, VARIANTS)


def _labels(path: Path) -> object:
    return load_labels(path, PERSONAS, VARIANTS)


CASES: list[tuple[str, Callable[[Path], object], str]] = [
    ("persona-unknown-key.yaml", load_persona, "favourite_colour"),
    ("persona-id-mismatch.yaml", load_persona, "id"),
    ("persona-no-objections.yaml", load_persona, "objections"),
    ("persona-reading-too-high.yaml", load_persona, "reading_level_max"),
    ("persona-reading-as-string.yaml", load_persona, "reading_level_max"),
    ("persona-bad-channel.yaml", load_persona, "channels.0"),
    ("persona-duplicate-channel.yaml", load_persona, "channels"),
    ("persona-duplicate-key.yaml", load_persona, "role"),
    ("persona-duplicate-objection.yaml", load_persona, "objections"),
    ("persona-keyword-no-words.yaml", load_persona, "objections.0.keywords"),
    ("variants-text-no-words.yaml", load_variant_set, "variants.0.text"),
    ("variants-duplicate-id.yaml", load_variant_set, "variants"),
    ("rubric-missing-limit.yaml", load_rubric, "limits.landing"),
    ("rubric-negative-weight.yaml", load_rubric, "weights.length"),
    ("rubric-not-yaml.yaml", load_rubric, "(file)"),
    ("judge-rating-too-high.yaml", _judge, "responses.0.rating"),
    ("judge-unknown-persona.yaml", _judge, "responses.0.persona"),
    ("judge-duplicate-pair.yaml", _judge, "responses"),
    ("labels-unknown-variant.yaml", _labels, "labels.0.variant"),
    ("labels-rating-as-string.yaml", _labels, "labels.0.rating"),
    ("prompt-unknown-placeholder.txt", load_prompt, "(file)"),
]


def test_every_invalid_fixture_has_a_case() -> None:
    assert sorted(p.name for p in INVALID.iterdir()) == sorted(name for name, _, _ in CASES)


@pytest.mark.parametrize(("name", "loader", "key"), CASES, ids=[c[0] for c in CASES])
def test_invalid_input_names_file_and_key(name: str, loader: Callable[[Path], object], key: str) -> None:
    path = INVALID / name
    with pytest.raises(InputError) as caught:
        loader(path)
    assert caught.value.path == path.as_posix()
    assert caught.value.key == key, str(caught.value)
    assert str(caught.value).startswith(f"{path.as_posix()}: {key}: ")


def test_duplicate_variant_id_across_sets(tmp_path: Path) -> None:
    for name in ("a.yaml", "b.yaml"):
        shutil.copy(FIXTURES / "variants" / "landing.yaml", tmp_path / name)
    with pytest.raises(InputError) as caught:
        load_variants(tmp_path)
    assert caught.value.path == (tmp_path / "b.yaml").as_posix()
    assert caught.value.key == "variants.0.id"
    assert "duplicate variant id 'L1'" in caught.value.message


def test_empty_directory_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(InputError) as caught:
        load_personas(tmp_path)
    assert caught.value.key == "(directory)"


def test_shipped_fixtures_load_in_id_order() -> None:
    assert [p.id for p in load_personas(FIXTURES / "personas")] == [
        "cafe-owner",
        "finance-lead",
        "ops-manager",
    ]
    assert [v.id for v in load_variants(FIXTURES / "variants")] == ["E1", "E2", "E3", "E4", "L1"]
    assert load_rubric(FIXTURES / "rubric.yaml").limits.for_channel("email") == 60


def test_text_is_nfc_normalised(tmp_path: Path) -> None:
    decomposed = "café"
    (tmp_path / "s.yaml").write_text(
        f"set: s\nproduct: Tillwise\nvariants:\n  - id: X\n    channel: email\n    text: {decomposed}\n",
        encoding="utf-8",
    )
    assert load_variant_set(tmp_path / "s.yaml").variants[0].text == "café"
