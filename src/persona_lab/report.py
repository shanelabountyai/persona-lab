"""The static HTML report (PRD 10): one file, no script, no external request.

It renders from the results JSON alone, so it can never disagree with ``score``. Every number goes through
``num`` and carries a ``data-source``; reason details (prose that contains numbers) are wrapped in a span
that names the reason's own sources.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal, NoReturn

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from persona_lab import STATEMENT
from persona_lab.calibration import CAVEAT, SYNTHETIC
from persona_lab.canonical import TIE_NOTE
from persona_lab.errors import InputError
from persona_lab.html import code, esc, num, table

# (name, foreground, background): every text and background pair used in CSS. A test checks contrast >= 4.5.
# Palette, type and layout follow the Phase 5 design brief and the "persona-lab Screens" mockups (D-032).
PALETTE = (
    ("body", "#1c2430", "#ffffff"),
    ("banner", "#ffffff", "#7a1f1f"),
    ("head", "#1c2430", "#eef1f4"),
    ("code", "#1c2430", "#f6f7f9"),
    ("muted", "#4b5563", "#ffffff"),
    ("muted head", "#4b5563", "#eef1f4"),
    ("blocked", "#8a1c1c", "#fdecec"),
    ("tied", "#1f3a5f", "#e7eef7"),
)
_P = {name: (fg, bg) for name, fg, bg in PALETTE}
_LINE = "#767676"  # borders only, never text; 3:1 against every background it sits on (D-033)
CSS = (
    f'body{{margin:0;font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;'
    f"color:{_P['body'][0]};background:{_P['body'][1]}}}"
    ".wrap{max-width:72rem;margin:0 auto;padding-left:1rem;padding-right:1rem}"
    "main{padding-top:2rem;padding-bottom:4rem}"
    f".banner{{color:{_P['banner'][0]};background:{_P['banner'][1]};padding:.75rem 0;font-weight:600}}"
    "h1,h2,h3,h4{line-height:1.25;margin:2rem 0 .75rem}"
    "h1{font-size:28px;margin-top:0}h2{font-size:22px;margin-top:2.5rem}h3{font-size:18px;margin-top:0}"
    "h4{font-size:16px;margin-top:1.5rem}"
    f".persona{{border:1px solid {_LINE};border-radius:6px;padding:1.5rem;margin:1rem 0}}"
    f".scroll{{overflow-x:auto;border:1px solid {_LINE};border-radius:4px;margin:.5rem 0 1rem}}"
    "table{border-collapse:collapse;width:100%;font-size:14px}"
    "caption{text-align:left;font-weight:600;padding:6px 8px}"
    f"th{{color:{_P['head'][0]};background:{_P['head'][1]};font-weight:600;vertical-align:bottom}}"
    f"th,td{{padding:6px 8px;text-align:left;border-top:1px solid {_LINE}}}"
    "td{vertical-align:top}"
    ".persona table{min-width:40rem}th{white-space:nowrap}"
    ".files{width:34%}.wide{width:38%}.narrow{max-width:40rem}"
    ".n{text-align:right}.num{font-variant-numeric:tabular-nums}.key{font-weight:600}"
    f".q{{color:{_P['muted'][0]}}}"
    f"th.q{{color:{_P['muted head'][0]};background:{_P['muted head'][1]}}}"
    f'code{{font:13px/1.4 ui-monospace,"SF Mono",Menlo,Consolas,monospace;color:{_P["code"][0]};'
    f"background:{_P['code'][1]};padding:1px 4px;border-radius:3px;word-break:break-all}}"
    ".badge{display:inline-block;font-size:13px;font-weight:600;padding:1px 8px;border-radius:999px;"
    "border:1px solid}"
    f".blocked{{color:{_P['blocked'][0]};background:{_P['blocked'][1]}}}"
    f".tied{{color:{_P['tied'][0]};background:{_P['tied'][1]}}}"
    "@media (max-width:40rem){.persona{padding:1rem .75rem}}"
    f"tr:has(.blocks) td{{color:{_P['blocked'][0]};background:{_P['blocked'][1]};font-weight:600}}"
)

REQUIRED = ("statement", "tool", "inputs", "judge", "tie_note", "personas", "calibration")

# The results JSON as ``score`` writes it (``canonical.results_json``). Strict: integers must be JSON integers
# (no 99.5, no 99.0, no true), strings must be strings, and no key may be missing or extra.
Count = Field(ge=0)
Text = Field(min_length=1)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class _Judge(_Strict):
    model: str = Text
    source: str = Text
    file: str = Text


class _Reason(_Strict):
    check: str = Text
    points: int = Count
    max_points: int = Count
    detail: str
    sources: list[str] = Field(min_length=1)
    data: dict[str, bool | int | str | list[str] | list[int]]


class _Pair(_Strict):
    variant: str = Text
    total: int = Count
    blocked: bool
    judge_origin: Literal["fixture", "template"]
    reasons: list[_Reason] = Field(min_length=1)


class _Ranked(_Strict):
    variant: str = Text
    rank: int = Field(ge=1)
    total: int = Count
    tied: bool
    blocked: bool


class _Persona(_Strict):
    id: str = Text
    name: str = Text
    role: str = Text
    goals: list[str]
    channels: list[str] = Field(min_length=1)
    source: str = Text
    ranking: list[_Ranked]
    pairs: list[_Pair]
    not_scored: list[str]


class _Agreement(_Strict):
    k: int = Count
    n: int = Count
    percent: int | None = Count
    text: str


class _CalibrationPair(_Strict):
    persona: str = Text
    variant: str = Text
    label: int = Count
    judge: int = Count
    origin: Literal["fixture", "template"]


class _Calibration(_Strict):
    label: str
    caveat: str
    labeller: str = Text
    pairs: list[_CalibrationPair]
    excluded_template: int = Count
    n: int = Count
    exact: _Agreement
    within_one: _Agreement


class _Results(_Strict):
    statement: str
    tool: str
    inputs: dict[str, str]
    judge: _Judge
    tie_note: str
    personas: list[_Persona]
    calibration: _Calibration


# The fixed wording ``score`` writes. The report renders these constants, never the file's copy, and a file
# whose copy differs is refused: a results file with a blank or edited statement is not persona-lab output.
FIXED = {
    ("statement",): STATEMENT,
    ("tie_note",): TIE_NOTE,
    ("calibration", "label"): SYNTHETIC,
    ("calibration", "caveat"): CAVEAT,
}


def _no_float(text: str) -> NoReturn:
    raise ValueError(f"float {text}")


def _refuse(name: str, key: str, message: str) -> NoReturn:
    raise InputError(name, key, message)


def _consistent(name: str, r: _Results) -> None:
    """Cross-field checks ``render`` relies on, so a hand-edited file exits 2 instead of crashing."""
    for i, p in enumerate(r.personas):
        where = f"personas.{i}"
        pairs = {pair.variant: pair for pair in p.pairs}
        if len(pairs) != len(p.pairs):
            _refuse(name, f"{where}.pairs", "duplicate variant")
        for j, pair in enumerate(p.pairs):
            if pair.total != sum(x.points for x in pair.reasons):
                _refuse(name, f"{where}.pairs.{j}.total", "does not equal the sum of its reasons' points")
            for m, reason in enumerate(pair.reasons):
                if reason.points > reason.max_points:
                    _refuse(name, f"{where}.pairs.{j}.reasons.{m}.points", "greater than max_points")
        ranked = [entry.variant for entry in p.ranking]
        if sorted(ranked) != sorted(pairs):
            _refuse(name, f"{where}.ranking", "must list each scored variant exactly once")
        for j, x in enumerate(p.ranking):
            pair = pairs[x.variant]
            if (x.total, x.blocked) != (pair.total, pair.blocked):
                _refuse(name, f"{where}.ranking.{j}", "total or blocked differs from its pair")
    for key in ("exact", "within_one"):
        a: _Agreement = getattr(r.calibration, key)
        if a.k > a.n:
            _refuse(name, f"calibration.{key}.k", "greater than n")
        if (a.n == 0) != (a.percent is None) or (a.n > 0 and a.percent != 100 * a.k // a.n):
            _refuse(name, f"calibration.{key}.percent", "must be floor(100 * k / n), or null when n is 0")


def load_results(path: Path) -> dict[str, Any]:
    """Read and validate a results file. Anything that is not persona-lab JSON is an input error (exit 2).

    The nested shape is checked against the schema above, floats are refused anywhere in the file
    (integers only), and the statement, tie note and calibration caveat must be the package's own wording.
    """
    name = path.as_posix()
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(name, "(file)", f"cannot read: {exc}") from None
    try:
        doc = json.loads(raw, parse_float=_no_float)
    except ValueError as exc:
        if str(exc).startswith("float "):
            raise InputError(
                name, "(file)", f"{exc} is not an integer; persona-lab results hold integers only"
            ) from None
        raise InputError(
            name, "(file)", "not valid JSON; expected the output of `persona-lab score`"
        ) from None
    if not isinstance(doc, dict):
        raise InputError(name, "(root)", "expected a JSON object from `persona-lab score`")
    for key in REQUIRED:
        if key not in doc:
            raise InputError(name, key, "missing; this is not persona-lab results JSON")
    if not str(doc["tool"]).startswith("persona-lab "):
        raise InputError(name, "tool", "not written by persona-lab")
    try:
        results = _Results.model_validate(doc)
    except ValidationError as exc:
        first = exc.errors()[0]
        key = ".".join(str(part) for part in first["loc"]) or "(root)"
        raise InputError(name, key, first["msg"]) from None
    for keys, expected in FIXED.items():
        value: Any = doc
        for k in keys:
            value = value[k]
        if value != expected:
            raise InputError(name, ".".join(keys), "differs from the wording persona-lab writes")
    _consistent(name, results)
    return doc


def _check_order(persona: dict[str, Any]) -> list[str]:
    order: list[str] = []
    for pair in persona["pairs"]:
        order.extend(r["check"] for r in pair["reasons"] if r["check"] not in order)
    return order


def _detail(r: dict[str, Any]) -> str:
    cls = "detail blocks" if r["data"].get("blocks") is True else "detail"
    return f'<span class="{cls}" data-source="{esc("; ".join(r["sources"]))}">{esc(r["detail"])}</span>'


def _persona_section(p: dict[str, Any]) -> str:
    pid = p["id"]
    base = f"results.json#personas.{pid}"
    checks = _check_order(p)
    by_variant = {pair["variant"]: pair for pair in p["pairs"]}
    rows = []
    for r in p["ranking"]:
        pair = by_variant[r["variant"]]
        pts = {x["check"]: x["points"] for x in pair["reasons"]}
        src = f"{base}.pairs.{r['variant']}"
        rows.append(
            [
                num(r["rank"], f"{base}.ranking.{r['variant']}.rank"),
                code(r["variant"]),
                " ".join(
                    f'<span class="badge {word}">{word}</span>'
                    for word, on in (("tied", r["tied"]), ("blocked", r["blocked"]))
                    if on
                ),
                num(r["total"], f"{src}.total"),
                *(num(pts[c], f"{src}.reasons.{c}.points") if c in pts else "" for c in checks),
                esc(pair["judge_origin"]),
            ]
        )
    out = [
        f"<h3>{esc(p['name'])} {code(pid)}</h3>",
        f'<p class="q">{esc(p["role"])}. Channels: {", ".join(code(c) for c in p["channels"])}. '
        f"Source: {code(p['source'])}.</p>",
    ]
    if rows:
        head = ["Rank", "Variant", "Status", "Total", *checks, "Judge origin"]
        cols = ["n key", "", "", "n key", *("n q" for _ in checks), "q"]
        out.append(table(head, rows, f"Ranking for {p['name']}", cols))
    else:
        out.append("<p>No variants on this persona's channels.</p>")
    if p["not_scored"]:
        out.append(
            f"<p>Not scored for this persona (channel not in its list): "
            f"{', '.join(code(v) for v in p['not_scored'])}.</p>"
        )
    for pair in p["pairs"]:
        src = f"{base}.pairs.{pair['variant']}"
        reasons = [
            [
                esc(r["check"]),
                num(r["points"], f"{src}.reasons.{r['check']}.points"),
                num(r["max_points"], f"{src}.reasons.{r['check']}.max_points"),
                _detail(r),
                "<br>".join(code(s) for s in r["sources"]),
            ]
            for r in pair["reasons"]
        ]
        out.append(f"<h4>{code(pair['variant'])}: total {num(pair['total'], f'{src}.total')}</h4>")
        out.append(
            table(
                ["Check", "Points", "Out of", "Detail", "Sources"],
                reasons,
                f"Reasons for {pair['variant']}",
                ["", "n", "n", "wide", ""],
            )
        )
    return '<section class="persona">\n' + "\n".join(out) + "\n</section>"


def _calibration_section(c: dict[str, Any]) -> str:
    base = "results.json#calibration"
    rows = [
        [
            code(x["persona"]),
            code(x["variant"]),
            num(x["label"], f"{base}.pairs.{x['persona']}.{x['variant']}.label"),
            num(x["judge"], f"{base}.pairs.{x['persona']}.{x['variant']}.judge"),
            esc(x["origin"]),
        ]
        for x in c["pairs"]
    ]
    out = [f"<h2>Calibration ({esc(SYNTHETIC)})</h2>", f"<p><strong>{esc(CAVEAT)}</strong></p>",
           f"<p>Labeller: {esc(c['labeller'])}.</p>"]  # fmt: skip
    if rows:
        cal = table(
            ["Persona", "Variant", "Label", "Judge", "Origin"],
            rows,
            "Judge against synthetic labels",
            ["", "", "n", "n", ""],
        )
        out.append(f'<div class="narrow">{cal}</div>')
    for key, title in (("exact", "Exact agreement"), ("within_one", "Within one point")):
        a = c[key]
        if a["n"] == 0:
            out.append(f"<p>{esc(title)}: no comparable pairs.</p>")
        else:
            out.append(
                f"<p>{esc(title)}: <b>{num(a['k'], f'{base}.{key}.k')} of {num(a['n'], f'{base}.{key}.n')} "
                f"({num(a['percent'], f'{base}.{key}.percent')}%)</b>.</p>"
            )
    out.append(
        f"<p>Pairs left out because the judge reply was a template, not a recorded one: "
        f"{num(c['excluded_template'], f'{base}.excluded_template')}.</p>"
    )
    return "\n".join(out)


HOW_TO_READ = (
    "Each persona has one table. The lowest rank number is best. Variants with the same rank are tied; "
    "within a tie they are listed by id, which is not a preference. A blocked variant (one with a banned "
    "term or an unsubstantiated claim) ranks below every unblocked one. Each cell is the points one "
    "check gave; inspect a number to see where it came from. The reasons below each table add up to its "
    "total.",
    "This page does not show how real people would react. It has no predicted lift, conversion rate or "
    "significance. The personas, messages, labels and judge replies are invented, the rubric's limits and "
    "weights are illustrative, and nothing here was scored by a real model.",
)


def render(doc: dict[str, Any]) -> str:
    inputs = [[code(path), code(digest)] for path, digest in doc["inputs"].items()]
    judge = doc["judge"]
    body = [
        f'<div class="banner" role="note"><div class="wrap">{esc(STATEMENT)}</div></div>',
        '<main class="wrap">',
        "<h1>persona-lab report</h1>",
        f"<p>{code(doc['tool'])}. Judge: {code(judge['model'])} ({esc(judge['source'])}), "
        f"file {code(judge['file'])}.</p>",
        "<h2>Inputs</h2>",
        table(["File", "SHA-256 of its bytes"], inputs, "Input files and their hashes", ["files"]),
        "<h2>Personas</h2>",
        f'<p class="muted">{esc(TIE_NOTE)}</p>',
        *(_persona_section(p) for p in doc["personas"]),
        _calibration_section(doc["calibration"]),
        "<h2>How to read this page, and what it does not show</h2>",
        *(f"<p>{esc(t)}</p>" for t in HOW_TO_READ),
        "</main>",
    ]
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>persona-lab report</title>\n<style>{CSS}</style></head>\n<body>\n"
        + "\n".join(body)
        + "\n</body></html>\n"
    )
