"""Phase 3: the static HTML report (PRD 10; PL-04, PL-07, PL-08, PL-11; E3-1 to E3-4)."""

from __future__ import annotations

import json
import re
import shutil
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from persona_lab import STATEMENT
from persona_lab.calibration import CAVEAT
from persona_lab.canonical import TIE_NOTE
from persona_lab.cli import app
from persona_lab.report import CSS, PALETTE, load_results, render

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
runner = CliRunner()
VOID = {"meta", "br", "link", "img", "hr", "input"}
NUMBER = re.compile(r"(?<![\w.#-])\d+(?![\w-])")


def _generate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    monkeypatch.chdir(ROOT)
    results, page = tmp_path / "results.json", tmp_path / "out" / "report.html"
    assert runner.invoke(app, ["score", "--out", str(results)]).exit_code == 0
    r = runner.invoke(app, ["report", "--results", str(results), "--out", str(page)])
    assert r.exit_code == 0, r.output
    return results, page


def test_e3_1_examples_have_not_drifted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    results, page = _generate(tmp_path, monkeypatch)
    assert results.read_bytes() == (EXAMPLES / "results.json").read_bytes(), (
        "regenerate examples/results.json"
    )
    assert page.read_bytes() == (EXAMPLES / "report.html").read_bytes(), "regenerate examples/report.html"


def test_e3_4_two_runs_are_byte_identical(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _, first = _generate(tmp_path / "a", monkeypatch)
    _, second = _generate(tmp_path / "b", monkeypatch)
    assert first.read_bytes() == second.read_bytes()


def test_e36_reversed_json_lists_render_identically_to_the_example() -> None:
    """The report is a pure function of the JSON; the JSON is already order-independent (test_determinism)."""
    doc = load_results(EXAMPLES / "results.json")
    assert render(doc) == render(json.loads(json.dumps(doc)))


class _Numbers(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, bool]] = []
        self.bare: list[str] = []
        self.sourced = 0
        self.attrs: list[tuple[str, str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for k, v in attrs:
            self.attrs.append((tag, k, v))
        if tag not in VOID:
            has = any(k == "data-source" and v for k, v in attrs)
            self.sourced += has
            self.stack.append((tag, has))

    def handle_endtag(self, tag: str) -> None:
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data: str) -> None:
        tags = [t for t, _ in self.stack]
        if "code" in tags or "style" in tags or "title" in tags or any(s for _, s in self.stack):
            return
        self.bare += NUMBER.findall(data)


def _parse(text: str) -> _Numbers:
    parser = _Numbers()
    parser.feed(text)
    return parser


def test_e3_2_every_number_carries_a_data_source() -> None:
    parsed = _parse((EXAMPLES / "report.html").read_text(encoding="utf-8"))
    assert parsed.sourced > 100
    assert parsed.bare == []


def test_number_checker_catches_an_unsourced_number() -> None:
    assert _parse("<p>score 42</p>").bare == ["42"]
    assert _parse('<p><span data-source="x">42</span></p>').bare == []


def test_no_script_and_no_external_request() -> None:
    text = (EXAMPLES / "report.html").read_text(encoding="utf-8")
    assert "<script" not in text.lower()
    assert "http://" not in text and "https://" not in text
    for tag, key, value in _parse(text).attrs:
        assert not key.startswith("on"), (tag, key)
        assert key not in {"src", "href", "action"}, (tag, key, value)
    assert "@import" not in CSS and "url(" not in CSS


def test_pl07_statement_in_html_and_readme() -> None:
    assert STATEMENT in (EXAMPLES / "report.html").read_text(encoding="utf-8")
    assert "Synthetic personas are not real customers." in (ROOT / "README.md").read_text(encoding="utf-8")


def test_pl08_calibration_is_labelled_synthetic() -> None:
    text = (EXAMPLES / "report.html").read_text(encoding="utf-8")
    assert "Calibration (synthetic labels only)" in text
    assert "not evidence that the judge matches real reviewers" in text


def _luminance(hex_colour: str) -> float:
    def channel(i: int) -> float:
        c = int(hex_colour[1 + 2 * i : 3 + 2 * i], 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(0) + 0.7152 * channel(1) + 0.0722 * channel(2)


def _contrast(a: str, b: str) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_text_and_background_contrast_is_at_least_4_5_to_1() -> None:
    for name, fg, bg in PALETTE:
        assert _contrast(fg, bg) >= 4.5, name
    assert _contrast("#ffffff", "#ffffff") == 1  # the helper itself


def test_every_text_or_background_colour_in_css_is_in_the_palette() -> None:
    used = set(re.findall(r"(?<![-\w])(?:color|background):(#[0-9a-f]{6})", CSS))
    assert used == {c for _, fg, bg in PALETTE for c in (fg, bg)}
    assert re.search(r"(?<![-\w])color:(?!#)", CSS) is None


def test_report_rejects_a_file_that_is_not_persona_lab_json(tmp_path: Path) -> None:
    out = tmp_path / "o" / "r.html"
    for text in ("not json", "[1, 2]", '{"tool": "persona-lab 0.1.0"}', '{"statement": "x"}'):
        bad = tmp_path / "bad.json"
        bad.write_text(text, encoding="utf-8")
        result = runner.invoke(app, ["report", "--results", str(bad), "--out", str(out)])
        assert result.exit_code == 2, text
        assert "bad.json" in result.output
        assert not out.exists() and not out.parent.exists()


def test_report_rejects_a_missing_file(tmp_path: Path) -> None:
    out = tmp_path / "r.html"
    result = runner.invoke(app, ["report", "--results", str(tmp_path / "none.json"), "--out", str(out)])
    assert result.exit_code == 2 and not out.exists()


def _example() -> dict[str, Any]:
    doc: dict[str, Any] = json.loads((EXAMPLES / "results.json").read_text(encoding="utf-8"))
    return doc


def _report_exit(tmp_path: Path, text: str) -> tuple[int, str, Path]:
    bad, out = tmp_path / "bad.json", tmp_path / "o" / "r.html"
    bad.write_text(text, encoding="utf-8")
    result = runner.invoke(app, ["report", "--results", str(bad), "--out", str(out)])
    return result.exit_code, result.output, out


def test_report_rejects_a_bad_nested_shape_with_exit_2(tmp_path: Path) -> None:
    """Five-lens item 2: ``{"judge": {}, "personas": [{}]}`` used to exit 1 with ``KeyError: 'model'``."""
    doc = _example()
    doc["judge"], doc["personas"] = {}, [{}]
    code_, output, out = _report_exit(tmp_path, json.dumps(doc))
    assert code_ == 2, output
    assert "bad.json: judge.model: Field required" in output
    assert not out.exists()
    doc = _example()
    doc["personas"] = [{}]
    code_, output, out = _report_exit(tmp_path, json.dumps(doc))
    assert code_ == 2 and "bad.json: personas.0.id: Field required" in output and not out.exists()


@pytest.mark.parametrize("value", ["99.5", "99.0", "1e2"])
def test_report_rejects_a_float_anywhere_with_exit_2(tmp_path: Path, value: str) -> None:
    """Integers only: a float total (or any float) is refused, never rendered."""
    text = (EXAMPLES / "results.json").read_text(encoding="utf-8")
    first_total = '"total": 75,'
    assert first_total in text
    code_, output, out = _report_exit(tmp_path, text.replace(first_total, f'"total": {value},', 1))
    assert code_ == 2, output
    assert "is not an integer" in output and not out.exists()


def test_report_rejects_a_boolean_or_string_where_an_integer_is_required(tmp_path: Path) -> None:
    for value in (True, "75"):
        doc = _example()
        doc["personas"][0]["pairs"][0]["total"] = value
        code_, output, out = _report_exit(tmp_path, json.dumps(doc))
        assert code_ == 2, (value, output)
        assert "personas.0.pairs.0.total" in output and not out.exists()


@pytest.mark.parametrize(
    "keys", [("statement",), ("tie_note",), ("calibration", "label"), ("calibration", "caveat")]
)
@pytest.mark.parametrize("value", ["", "Edited wording."])
def test_report_refuses_a_file_whose_fixed_wording_differs(
    tmp_path: Path, keys: tuple[str, ...], value: str
) -> None:
    """Five-lens item 2: a blank statement used to render a page with no synthetic statement at all."""
    doc = _example()
    target = doc
    for k in keys[:-1]:
        target = target[k]
    target[keys[-1]] = value
    code_, output, out = _report_exit(tmp_path, json.dumps(doc))
    assert code_ == 2, output
    assert f"bad.json: {'.'.join(keys)}: differs from the wording persona-lab writes" in output
    assert not out.exists()


def test_report_takes_the_statement_and_caveat_from_the_package_not_the_file() -> None:
    doc = _example()
    doc["statement"], doc["calibration"]["caveat"] = "", ""
    page = render(doc)
    assert STATEMENT in page and CAVEAT in page and TIE_NOTE in page


def test_report_rejects_inconsistent_results_with_exit_2(tmp_path: Path) -> None:
    cases: list[tuple[str, Any]] = [
        ("personas.0.pairs.0.total", lambda d: d["personas"][0]["pairs"][0].update(total=1)),
        ("personas.0.ranking", lambda d: d["personas"][0]["ranking"][0].update(variant="Z9")),
        ("personas.0.ranking.0", lambda d: d["personas"][0]["ranking"][0].update(total=1)),
        ("calibration.exact.percent", lambda d: d["calibration"]["exact"].update(percent=99)),
        ("calibration.exact.k", lambda d: d["calibration"]["exact"].update(k=99)),
        ("personas.0.pairs.0.extra", lambda d: d["personas"][0]["pairs"][0].update(extra=1)),
    ]
    for key, edit in cases:
        doc = _example()
        edit(doc)
        code_, output, out = _report_exit(tmp_path, json.dumps(doc))
        assert code_ == 2, (key, output)
        assert f"bad.json: {key}" in output, (key, output)
        assert not out.exists()


def test_report_escapes_text(tmp_path: Path) -> None:
    doc = json.loads((EXAMPLES / "results.json").read_text(encoding="utf-8"))
    doc["personas"][0]["name"] = "<script>alert(1)</script>"
    assert "<script" not in render(doc)


# PL-11 -------------------------------------------------------------------------------------------------

FORBIDDEN = re.compile(r"\b(live|launched|in production|users?|PMI|26 to 3|customers?)\b", re.IGNORECASE)
# Lines that state the rules: one row per allowed occurrence, `<path>\t<exact stripped line>` (D-017, D-028).
# A row allows that line once in that file, so a copy elsewhere, or a second copy in the same file, fails.
ALLOWED = Counter(
    tuple(row.split("\t", 1))
    for row in (Path(__file__).parent / "pl11_allowlist.txt").read_text(encoding="utf-8").splitlines()
)


SCANNED_ROOTS = ("README.md", "CLAUDE.md", "docs", "fixtures", "examples")


def _scanned(root: Path = ROOT) -> list[Path]:
    roots = [root / name for name in SCANNED_ROOTS]
    files = [f for r in roots for f in ([r] if r.is_file() else r.rglob("*")) if f.is_file()]
    return sorted(f for f in files if f.suffix in {".md", ".yaml", ".txt", ".html", ".json"})


def _hits(root: Path = ROOT) -> tuple[list[str], Counter[tuple[str, str]]]:
    bad: list[str] = []
    seen: Counter[tuple[str, str]] = Counter()
    for f in _scanned(root):
        rel = str(f.relative_to(root))
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not FORBIDDEN.search(line):
                continue
            key = (rel, line.strip())
            if seen[key] < ALLOWED[key]:
                seen[key] += 1
            elif f.parent == root / "examples" and not FORBIDDEN.search(line.replace(STATEMENT, "")):
                continue  # in examples/ the word may appear only inside the full statement
            else:
                bad.append(f"{rel}:{n}: {line.strip()[:100]}")
    return bad, seen


def test_pl11_no_forbidden_wording() -> None:
    bad, _ = _hits()
    assert bad == []


def test_pl11_allowlist_has_no_stale_entries() -> None:
    _, seen = _hits()
    assert seen == ALLOWED


def test_pl11_scanner_catches_a_new_occurrence(tmp_path: Path) -> None:
    assert FORBIDDEN.search("The tool is live now") and FORBIDDEN.search("Our users love it")
    assert FORBIDDEN.search("real customers") and not FORBIDDEN.search("delivery of deliverables")


# Five-lens item 8 (D-029): the palette tests above read only `color:` and `background:` with six hex digits.
HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")
# Non-text colours in CSS, with the backgrounds they sit on. WCAG 1.4.11 asks 3:1 for them.
NON_TEXT = (("cell border", "#767676", ("#ffffff", "#e8e8e8", "#eef1f4")),)


def _six(hex_colour: str) -> str:
    digits = hex_colour[1:].lower()
    return "#" + ("".join(d * 2 for d in digits) if len(digits) == 3 else digits)


def test_every_colour_in_css_is_a_palette_or_non_text_colour() -> None:
    """Any property, any hex form: a new colour (say `background-color:#ccc`) fails until it is listed."""
    used = {_six(m.group(0)) for m in HEX.finditer(CSS)}
    listed = {c for _, fg, bg in PALETTE for c in (fg, bg)} | {c for _, c, _ in NON_TEXT}
    assert used == listed
    assert re.search(r"rgba?\(|hsla?\(", CSS) is None  # every colour is a hex the scan can see


def test_non_text_colours_have_3_to_1_contrast() -> None:
    for name, colour, backgrounds in NON_TEXT:
        for bg in backgrounds:
            assert _contrast(colour, bg) >= 3, (name, bg)
    assert _six("#abc") == "#aabbcc"


def test_e36_html_is_byte_identical_whatever_order_the_input_files_arrive_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """E-36's HTML half for real: inputs copied in reverse creation order give the checked-in report."""
    fixtures = ROOT / "fixtures"
    files = sorted(p for p in fixtures.rglob("*") if p.is_file() and "cases" not in p.parts)
    for src in reversed(files):
        target = tmp_path / "fixtures" / src.relative_to(fixtures)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(src.read_bytes())
    monkeypatch.chdir(tmp_path)
    assert runner.invoke(app, ["score", "--out", "results.json"]).exit_code == 0
    assert runner.invoke(app, ["report", "--results", "results.json", "--out", "report.html"]).exit_code == 0
    assert (tmp_path / "report.html").read_bytes() == (EXAMPLES / "report.html").read_bytes()


def test_pl11_allowlist_pins_each_line_to_its_file_and_count(tmp_path: Path) -> None:
    """Five-lens item 11 (D-028): an allowed line copied to another file, or twice into its own file, fails;
    and in examples/ a forbidden word outside the statement fails even on a line that holds the statement.
    Each probe runs on a copy of the scanned tree under ``tmp_path``."""
    path, text = next(iter(ALLOWED))
    probes = (("docs/probe.md", text), (path, text), ("examples/probe.txt", f"{STATEMENT} Loved by users."))
    for name, extra in probes:
        root = tmp_path / name.replace("/", "_")
        root.mkdir()
        for part in SCANNED_ROOTS:
            src = ROOT / part
            (shutil.copytree if src.is_dir() else shutil.copyfile)(src, root / part)
        assert _hits(root)[0] == []  # the copy is clean before the probe
        target = root / name
        with target.open("a", encoding="utf-8") as fh:
            fh.write(f"\n{extra}\n")
        bad, _ = _hits(root)
        assert [b.split(":")[0] for b in bad] == [name], bad
