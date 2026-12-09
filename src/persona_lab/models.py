"""Input models (PRD 4). Strict types, no unknown keys, frozen.

Each loaded object remembers where it came from (``path``, and ``ref`` for a variant) so that every reason
can name its sources. Those are set by :mod:`persona_lab.load`, never read from the file.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, field_validator

from persona_lab.text import tokens

Channel = Literal["email", "ad", "landing"]
_SLUG = r"^[a-z0-9-]+$"


def _has_words(value: str) -> str:
    if not tokens(value):
        raise ValueError("has no words")
    return value


def _terms(values: list[str]) -> list[str]:
    for i, value in enumerate(values):
        if not tokens(value):
            raise ValueError(f"item {i} ({value!r}) has no words")
    return values


def _unique(values: list[str], what: str) -> None:
    seen: set[str] = set()
    for value in values:
        if value in seen:
            raise ValueError(f"duplicate {what} {value!r}")
        seen.add(value)


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class _Located(_Model):
    _path: str = PrivateAttr(default="<memory>")

    @property
    def path(self) -> str:
        return self._path


class Objection(_Model):
    id: str = Field(pattern=_SLUG)
    text: str = Field(min_length=1)
    keywords: list[str] = Field(min_length=1)

    _keywords = field_validator("keywords")(_terms)


class Persona(_Located):
    id: str = Field(pattern=_SLUG)
    name: str = Field(min_length=1)
    role: str = Field(min_length=1)
    goals: list[str] = Field(min_length=1, max_length=10)
    channels: list[Channel] = Field(min_length=1)
    reading_level_max: int = Field(ge=0, le=20)
    vocabulary: list[str] = Field(max_length=50)
    objections: list[Objection] = Field(min_length=1, max_length=10)

    _vocabulary = field_validator("vocabulary")(_terms)

    @field_validator("channels")
    @classmethod
    def _unique_channels(cls, values: list[Channel]) -> list[Channel]:
        _unique(list(values), "channel")
        return values

    @field_validator("objections")
    @classmethod
    def _unique_objections(cls, values: list[Objection]) -> list[Objection]:
        _unique([o.id for o in values], "objection id")
        return values


class Variant(_Located):
    id: str = Field(pattern=r"^[A-Za-z0-9-]+$")
    channel: Channel
    text: str
    disclaimer: str | None = None
    substantiation: dict[str, str] = Field(default_factory=dict)

    _ref: str = PrivateAttr(default="<memory>")
    _text = field_validator("text")(_has_words)

    @field_validator("substantiation")
    @classmethod
    def _claim_keys(cls, values: dict[str, str]) -> dict[str, str]:
        _terms(list(values))
        return values

    @property
    def ref(self) -> str:
        """``<file>#<key>`` of this variant, e.g. ``fixtures/variants/spring-email.yaml#variants.E1``."""
        return self._ref


class VariantSet(_Located):
    set: str = Field(pattern=_SLUG)
    product: str = Field(min_length=1)
    variants: list[Variant] = Field(min_length=1)

    @field_validator("variants")
    @classmethod
    def _unique_variants(cls, values: list[Variant]) -> list[Variant]:
        _unique([v.id for v in values], "variant id")
        return values


class Limits(_Model):
    email: int = Field(gt=0)
    ad: int = Field(gt=0)
    landing: int = Field(gt=0)

    def for_channel(self, channel: Channel) -> int:
        return {"email": self.email, "ad": self.ad, "landing": self.landing}[channel]


class Disclaimer(_Model):
    id: str = Field(pattern=_SLUG)
    triggers: list[str] = Field(min_length=1)
    text: str

    _triggers = field_validator("triggers")(_terms)
    _text = field_validator("text")(_has_words)


class Weights(_Model):
    reading: int = Field(ge=0)
    reading_step: int = Field(ge=0)
    length: int = Field(ge=0)
    banned: int = Field(ge=0)
    claims: int = Field(ge=0)
    disclaimer: int = Field(ge=0)
    jargon_clear: int = Field(ge=0)
    vocabulary: int = Field(ge=0)
    objections: int = Field(ge=0)
    judge_per_point: int = Field(ge=0)


class Rubric(_Located):
    limits: Limits
    banned_terms: list[str]
    claim_terms: list[str]
    disclaimers: list[Disclaimer]
    jargon: list[str]
    weights: Weights

    _banned = field_validator("banned_terms")(_terms)
    _claims = field_validator("claim_terms")(_terms)
    _jargon = field_validator("jargon")(_terms)

    @field_validator("disclaimers")
    @classmethod
    def _unique_disclaimers(cls, values: list[Disclaimer]) -> list[Disclaimer]:
        _unique([d.id for d in values], "disclaimer id")
        return values


Rating = Annotated[int, Field(ge=0, le=5)]


class JudgeResponse(_Model):
    persona: str = Field(pattern=_SLUG)
    variant: str = Field(pattern=r"^[A-Za-z0-9-]+$")
    prompt_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    rating: Rating
    rationale: str = Field(min_length=1)


class JudgeFile(_Located):
    """Recorded fake-judge replies (PRD 4.4). At most one per (persona, variant)."""

    model: str = Field(min_length=1)
    source: str = Field(min_length=1)
    responses: list[JudgeResponse]

    @field_validator("responses")
    @classmethod
    def _unique_pairs(cls, values: list[JudgeResponse]) -> list[JudgeResponse]:
        _unique([f"{r.persona}/{r.variant}" for r in values], "persona/variant pair")
        return values


class Label(_Model):
    persona: str = Field(pattern=_SLUG)
    variant: str = Field(pattern=r"^[A-Za-z0-9-]+$")
    rating: Rating


class LabelFile(_Located):
    """Synthetic calibration labels (PRD 4.5). At most one per (persona, variant)."""

    labeller: str = Field(min_length=1)
    labels: list[Label]

    @field_validator("labels")
    @classmethod
    def _unique_pairs(cls, values: list[Label]) -> list[Label]:
        _unique([f"{label.persona}/{label.variant}" for label in values], "persona/variant pair")
        return values
