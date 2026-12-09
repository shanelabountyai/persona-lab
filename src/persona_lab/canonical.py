"""Canonical results JSON (PRD 10): sorted keys, ``ensure_ascii=False``, two-space indent, trailing newline.

It carries the SHA-256 of every input file and no timestamp, so the same inputs give the same bytes. Input
hashes are of the raw file bytes: reordering entries inside a file changes its hash by design (D-013).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from persona_lab import STATEMENT, __version__
from persona_lab.calibration import CAVEAT, SYNTHETIC, Agreement, Calibration
from persona_lab.checks import Reason
from persona_lab.models import JudgeFile
from persona_lab.scoring import PersonaResult

TIE_NOTE = (
    "Tied variants share a rank. Within a tie they are listed by variant id, which is not a preference."
)


def file_hashes(paths: Iterable[Path]) -> dict[str, str]:
    return {p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}


def _reason(r: Reason) -> dict[str, Any]:
    data = {k: list(v) if isinstance(v, tuple) else v for k, v in r.data.items()}
    return {"check": r.check, "points": r.points, "max_points": r.max_points, "detail": r.detail,
            "sources": list(r.sources), "data": data}  # fmt: skip


def _persona(result: PersonaResult) -> dict[str, Any]:
    p = result.persona
    return {
        "id": p.id,
        "name": p.name,
        "role": p.role,
        "goals": list(p.goals),
        "channels": list(p.channels),
        "source": p.path,
        "ranking": [vars(r) for r in result.ranking],
        "pairs": [
            {
                "variant": s.variant,
                "total": s.total,
                "blocked": s.blocked,
                "judge_origin": s.judge_origin,
                "reasons": [_reason(r) for r in s.reasons],
            }
            for s in result.pairs
        ],
        "not_scored": list(result.not_scored),
    }


def _agreement(a: Agreement) -> dict[str, Any]:
    return {"k": a.k, "n": a.n, "percent": a.percent, "text": str(a)}


def calibration_json(c: Calibration) -> dict[str, Any]:
    return {
        "label": SYNTHETIC,
        "caveat": CAVEAT,
        "labeller": c.labeller,
        "pairs": [vars(p) for p in c.pairs],
        "excluded_template": c.excluded,
        "n": c.n,
        "exact": _agreement(c.exact),
        "within_one": _agreement(c.within_one),
    }


def results_json(
    results: tuple[PersonaResult, ...], calibration: Calibration, judge: JudgeFile, inputs: dict[str, str]
) -> dict[str, Any]:
    return {
        "statement": STATEMENT,
        "tool": f"persona-lab {__version__}",
        "inputs": inputs,
        "judge": {"model": judge.model, "source": judge.source, "file": judge.path},
        "tie_note": TIE_NOTE,
        "personas": [_persona(r) for r in results],
        "calibration": calibration_json(calibration),
    }


def dumps(doc: dict[str, Any]) -> str:
    return json.dumps(doc, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
