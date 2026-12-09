"""The judge step (PRD 7). ``FakeJudge`` replays recorded replies and never makes a call.

A reply is used only when the prompt it was recorded against hashes the same as the prompt rendered now.
Anything else gets the template fallback: a neutral rating 3, labelled ``template`` (D-009).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from string import Template
from typing import Literal, Protocol

import yaml

from persona_lab.models import JudgeFile, JudgeResponse, Persona, Variant

Origin = Literal["fixture", "template"]
NEUTRAL = 3
TEMPLATE_SOURCE = "template:neutral"


@dataclass(frozen=True)
class JudgeReply:
    rating: int
    rationale: str
    origin: Origin
    source: str


class Judge(Protocol):
    def __call__(self, persona: Persona, variant: Variant) -> JudgeReply: ...


def canonical_persona(persona: Persona) -> str:
    """The persona as YAML with sorted keys: what the prompt shows the judge."""
    return yaml.safe_dump(persona.model_dump(mode="json"), sort_keys=True, allow_unicode=True)


def render(prompt: Template, persona: Persona, variant: Variant) -> str:
    return prompt.substitute(persona=canonical_persona(persona), channel=variant.channel, text=variant.text)


def prompt_sha256(prompt: Template, persona: Persona, variant: Variant) -> str:
    return hashlib.sha256(render(prompt, persona, variant).encode("utf-8")).hexdigest()


class FakeJudge:
    def __init__(self, prompt: Template, responses: JudgeFile) -> None:
        self.prompt = prompt
        self.path = responses.path
        self.recorded: dict[tuple[str, str], JudgeResponse] = {
            (r.persona, r.variant): r for r in responses.responses
        }

    def __call__(self, persona: Persona, variant: Variant) -> JudgeReply:
        recorded = self.recorded.get((persona.id, variant.id))
        if recorded is not None and recorded.prompt_sha256 == prompt_sha256(self.prompt, persona, variant):
            source = f"{self.path}#{persona.id}/{variant.id}"
            return JudgeReply(recorded.rating, recorded.rationale, "fixture", source)
        if recorded is None:
            why = f"No recorded judge response for persona {persona.id} and variant {variant.id}"
        else:
            why = "Recorded judge response is stale (prompt changed)"
        rationale = f"{why}; neutral rating {NEUTRAL} of 5 applied."
        return JudgeReply(NEUTRAL, rationale, "template", TEMPLATE_SOURCE)
