"""Print the prompt SHA-256 for every recorded judge response, so fixtures can be (re)written by hand.

Run from the repo root: ``uv run python scripts/prompt_hashes.py``. It lives outside ``src/`` on purpose
(PHASE-2-PLAN.md): the package only checks hashes, it never writes them.
"""

from __future__ import annotations

from pathlib import Path

from persona_lab.judge import prompt_sha256
from persona_lab.load import load_personas, load_prompt, load_variants, read_yaml

personas = {p.id: p for p in load_personas(Path("fixtures/personas"))}
variants = {v.id: v for v in load_variants(Path("fixtures/variants"))}
prompt = load_prompt(Path("fixtures/judge/prompt.txt"))
doc = read_yaml(Path("fixtures/judge/responses.yaml"))
assert isinstance(doc, dict)
for entry in doc["responses"]:
    digest = prompt_sha256(prompt, personas[entry["persona"]], variants[entry["variant"]])
    status = "ok" if entry["prompt_sha256"] == digest else "CHANGED"
    print(f"{entry['persona']}/{entry['variant']}: {digest} {status}")
