# NEXT: persona-lab

## ▶ 2026-12-09: Phase 3 built on `phase-3`, draft pull request → `phase-2` (local session)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers.

**Built:**

- `html.py` (`num`, `code`, `table`, escaping) and `report.py` (reads the results JSON only; six sections of
  PRD 10). `persona-lab report --results FILE --out FILE`; a file that is not persona-lab JSON exits 2 and
  writes nothing.
- `examples/results.json` and `examples/report.html`, generated from the shipped fixtures; a test regenerates
  both and fails on any difference.
- `tests/test_report.py`: drift check, byte-identical reruns, a parser that finds a `data-source` on every
  number, no script and no external request, WCAG contrast of every colour pair, escaping, and PL-11 (wording
  scan with an exact-line allowlist in `tests/pl11_allowlist.txt`, stale entries fail).
- D-016 (reason detail spans carry the reason's sources), D-017 (PL-11 allowlist and scan scope). Taken without
  Shane at the keyboard; review them.
- `docs/persona-lab/PHASE-4-PLAN.md`. README status line updated.

**Gate, local:** `uv sync --locked` (exit 0), `ruff check` (clean), `ruff format --check` (35 files already
formatted), `mypy` (no issues, 23 source files), `pytest` (111 passed).
**CI:** green on [#4](https://github.com/shanelabountyai/persona-lab/pull/4) (push and pull request runs).
**Mutation checks:** changing the example page failed the drift test; removing `data-source` from `num`
failed the every-number test. Both restored.

**Not verified:** the page was not opened in a browser. Contrast is computed with WCAG float arithmetic inside
the test (not in any result). Scrolling and narrow-screen layout are unchecked.

**You:**

- You: review the four draft pull requests (#1 to #4) and D-016, D-017.
- You: open `examples/report.html` in a browser and look at it.
- You: say go for Phase 4 when ready (`PHASE-4-PLAN.md`).

**Next:** Phase 4 on branch `phase-4` from `phase-3`: demo script, exec brief, LinkedIn drafts, cost review,
release notes.
