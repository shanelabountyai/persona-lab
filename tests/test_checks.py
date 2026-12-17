"""Every reason names sorted ``<file>#<key>`` sources and stays within its maximum (PL-02, rubric part)."""

from __future__ import annotations

from pathlib import Path

import pytest

from persona_lab.checks import CHECKS, reading
from persona_lab.load import load_personas, load_rubric, load_variants

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def _at_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)


def test_every_reason_has_sorted_sources_and_bounded_points() -> None:
    personas = load_personas(Path("fixtures/personas"))
    variants = load_variants(Path("fixtures/variants"))
    rubric = load_rubric(Path("fixtures/rubric.yaml"))
    for persona in personas:
        for variant in variants:
            for name, check in CHECKS:
                reason = check(variant, persona, rubric)
                assert reason.check == name
                assert reason.sources and list(reason.sources) == sorted(reason.sources)
                assert all("#" in s for s in reason.sources)
                assert 0 <= reason.points <= reason.max_points
                assert isinstance(reason.points, int) and not isinstance(reason.points, bool)
                if name in ("banned", "claims"):
                    assert reason.data["blocks"] is (reason.points == 0)


def test_reading_sources_name_persona_rubric_and_variant() -> None:
    persona = next(p for p in load_personas(Path("fixtures/personas")) if p.id == "cafe-owner")
    variant = next(v for v in load_variants(Path("fixtures/variants")) if v.id == "E1")
    reason = reading(variant, persona, load_rubric(Path("fixtures/rubric.yaml")))
    assert reason.sources == (
        "fixtures/personas/cafe-owner.yaml#reading_level_max",
        "fixtures/rubric.yaml#weights.reading",
        "fixtures/rubric.yaml#weights.reading_step",
        "fixtures/variants/spring-email.yaml#variants.E1.text",
    )
    assert reason.detail == "ARI grade 8, 1 over this persona's maximum of 7; 5 points off per grade over."


def test_check_order_is_the_prd_reason_order() -> None:
    assert [name for name, _ in CHECKS] == [
        "reading", "length", "banned", "claims", "disclaimer", "jargon_clear", "vocabulary", "objections",
    ]  # fmt: skip
