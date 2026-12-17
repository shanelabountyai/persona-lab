"""The static HTML report (PRD 10): one file, no script, no external request.

It renders from the results JSON alone, so it can never disagree with ``score``. Every number goes through
``num`` and carries a ``data-source``; reason details (prose that contains numbers) are wrapped in a span
that names the reason's own sources.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from persona_lab.errors import InputError
from persona_lab.html import code, esc, num, table

# (name, foreground, background): every text and background pair used in CSS. A test checks contrast >= 4.5.
PALETTE = (
    ("body", "#1a1a1a", "#ffffff"),
    ("banner", "#ffffff", "#7a1f1f"),
    ("head", "#1a1a1a", "#e8e8e8"),
    ("blocked", "#7a1f1f", "#ffffff"),
    ("muted", "#4a4a4a", "#ffffff"),
)
_P = {name: (fg, bg) for name, fg, bg in PALETTE}
CSS = (
    f"body{{font:16px/1.5 system-ui,sans-serif;max-width:68rem;margin:0 auto;padding:1rem;"
    f"color:{_P['body'][0]};background:{_P['body'][1]}}}"
    f".banner{{color:{_P['banner'][0]};background:{_P['banner'][1]};padding:.75rem 1rem;font-weight:600}}"
    "table{border-collapse:collapse;width:100%;margin:1rem 0}"
    "caption{text-align:left;font-weight:600;padding:.25rem 0}"
    f"th{{color:{_P['head'][0]};background:{_P['head'][1]}}}"
    "th,td{border:1px solid #767676;padding:.25rem .5rem;text-align:left;vertical-align:top}"
    f".blocked{{color:{_P['blocked'][0]};background:{_P['blocked'][1]};font-weight:600}}"
    f".muted{{color:{_P['muted'][0]};background:{_P['muted'][1]}}}"
    "code{font:13px ui-monospace,monospace;word-break:break-all}"
)

REQUIRED = ("statement", "tool", "inputs", "judge", "tie_note", "personas", "calibration")


def load_results(path: Path) -> dict[str, Any]:
    """Read a results file. Anything that is not persona-lab JSON is an input error (exit 2)."""
    name = path.as_posix()
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise InputError(name, "(file)", f"cannot read: {exc.strerror}") from None
    except ValueError:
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
    return doc


def _check_order(persona: dict[str, Any]) -> list[str]:
    order: list[str] = []
    for pair in persona["pairs"]:
        order.extend(r["check"] for r in pair["reasons"] if r["check"] not in order)
    return order


def _detail(r: dict[str, Any]) -> str:
    return f'<span class="detail" data-source="{esc("; ".join(r["sources"]))}">{esc(r["detail"])}</span>'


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
                "tied" if r["tied"] else "",
                '<span class="blocked">blocked</span>' if r["blocked"] else "",
                num(r["total"], f"{src}.total"),
                *(num(pts[c], f"{src}.reasons.{c}.points") if c in pts else "" for c in checks),
                esc(pair["judge_origin"]),
            ]
        )
    out = [
        f"<h3>{esc(p['name'])} ({code(pid)})</h3>",
        f"<p>{esc(p['role'])}. Channels: {', '.join(code(c) for c in p['channels'])}. "
        f"Source: {code(p['source'])}.</p>",
    ]
    if rows:
        head = ["Rank", "Variant", "Tied", "Blocked", "Total", *checks, "Judge origin"]
        out.append(table(head, rows, f"Ranking for {p['name']}"))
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
                ["Check", "Points", "Out of", "Detail", "Sources"], reasons, f"Reasons for {pair['variant']}"
            )
        )
    return "\n".join(out)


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
    out = [f"<h2>Calibration ({esc(c['label'])})</h2>", f"<p><strong>{esc(c['caveat'])}</strong></p>",
           f"<p>Labeller: {esc(c['labeller'])}.</p>"]  # fmt: skip
    if rows:
        out.append(
            table(["Persona", "Variant", "Label", "Judge", "Origin"], rows, "Judge against synthetic labels")
        )
    for key, title in (("exact", "Exact agreement"), ("within_one", "Within one point")):
        a = c[key]
        if a["n"] == 0:
            out.append(f"<p>{esc(title)}: no comparable pairs.</p>")
        else:
            out.append(
                f"<p>{esc(title)}: {num(a['k'], f'{base}.{key}.k')} of {num(a['n'], f'{base}.{key}.n')} "
                f"({num(a['percent'], f'{base}.{key}.percent')}%).</p>"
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
        f'<div class="banner" role="note">{esc(doc["statement"])}</div>',
        "<h1>persona-lab report</h1>",
        f"<p>{code(doc['tool'])}. Judge: {code(judge['model'])} ({esc(judge['source'])}), "
        f"file {code(judge['file'])}.</p>",
        "<h2>Inputs</h2>",
        table(["File", "SHA-256 of its bytes"], inputs, "Input files and their hashes"),
        "<h2>Personas</h2>",
        f'<p class="muted">{esc(doc["tie_note"])}</p>',
        *(_persona_section(p) for p in doc["personas"]),
        _calibration_section(doc["calibration"]),
        "<h2>How to read this page, and what it does not show</h2>",
        *(f"<p>{esc(t)}</p>" for t in HOW_TO_READ),
    ]
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>persona-lab report</title>\n<style>{CSS}</style></head>\n<body>\n"
        + "\n".join(body)
        + "\n</body></html>\n"
    )
