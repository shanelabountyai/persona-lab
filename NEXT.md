# NEXT: persona-lab

## ▶ 2026-12-08: Phase 2 built on `phase-2`, draft pull request → `phase-1` (local session)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers.

**Built:**

- `judge.py`: `FakeJudge` renders `fixtures/judge/prompt.txt` with the persona's canonical YAML and the
  variant, hashes it with SHA-256, and replays a recorded reply only when the hash matches. Otherwise it gives
  the neutral rating 3, labelled template, saying "no recorded response" or "stale". It makes no call.
- `scoring.py`: on-channel pairs only, nine reasons in PRD order, total = sum of points, blocked, competition
  ranking with tied markers.
- `calibration.py`: template pairs excluded and counted; `k of n` and `floor(100*k/n)`; `n = 0` gives "no
  comparable pairs" and no percentage. Labelled synthetic labels only everywhere.
- `canonical.py`: sorted-key JSON with input file hashes, the statement and no timestamp.
- `persona-lab score --out results.json` and `persona-lab calibrate`.
- Fixtures: judge prompt and five recorded replies, six synthetic labels (they reproduce E-34), golden
  cases E-24 to E-36, six new invalid files. `scripts/prompt_hashes.py` writes nothing; it prints hashes.
- Decisions D-013 (input hashes are raw bytes; how PL-03 is tested), D-014 (prompt rendering), D-015
  (unknown persona or variant in responses or labels is an input error). Taken without Shane at the
  keyboard; review them.
- `docs/persona-lab/PHASE-3-PLAN.md`.

**Gate, local:** `uv sync --locked` (exit 0), `ruff check` ("All checks passed!"), `ruff format --check`
("30 files already formatted"), `mypy` ("Success: no issues found in 20 source files"), `pytest`
("95 passed").

- **No PRD expected value was edited.** All 36 golden cases passed on the first run.
- **Mutation checks:** making E-32 rank E3 third failed `test_golden_case[E-32]`; appending a line to
  `prompt.txt` turned the recorded replies stale and failed E-24, E-28, E-32 and E-34. Both files were then
  restored.

**CI:** green on [#3](https://github.com/shanelabountyai/persona-lab/pull/3) (push and pull request runs, both pass).

**Open:** PRD section 11 says Phase 2 covers "E-24 to E-35", but section 12
and the Phase 2 plan include E-36. Left as is; E-36 is covered.

**You:**

- You: review the three draft pull requests (#1, #2, Phase 2), and D-013 to D-015.
- You: say go for Phase 3 when ready (`PHASE-3-PLAN.md`).

**Next:** Phase 3 on branch `phase-3` from `phase-2`: the static HTML report.
