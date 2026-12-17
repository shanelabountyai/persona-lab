# NEXT: persona-lab

## ▶ 2026-12-08: Phase 1 built on `phase-1`, draft pull request → `kickoff` (local session)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers.

**Built:**

- Text primitives (`text.py`).
- Strict models and loaders. They reject duplicate YAML keys, NFC-normalise text, and every error names its
  file and key.
- The eight rubric checks, each returning a reason with sorted `<file>#<key>` sources (`checks.py`).
- `persona-lab check`.
- Fixtures: three personas, the rubric, two variant sets, 15 invalid files, and golden cases E-01 to E-23.
- `docs/persona-lab/PHASE-2-PLAN.md`.

**Gate, local:** `uv sync --locked`, `ruff check` ("All checks passed!"), `ruff format --check` ("22 files
already formatted"), `mypy` ("Success: no issues found in 14 source files") and `pytest` ("63 passed in
1.05s") all exit 0.

- **No PRD expected value was edited.** All 23 golden cases passed on the first run.
- **Mutation check:** changing E-15's grade to 9 made `test_golden_case[E-15]` fail with "grade is 8, PRD
  says 9". The file was then restored.

**Open:** CI on the Phase 1 pull request. Draft pull requests #1 (`kickoff` → `main`) and Phase 1
(`phase-1` → `kickoff`) are both unmerged by design (D-001).

**You:**

- You: review both draft pull requests.
- You: say go for Phase 2 when ready (`PHASE-2-PLAN.md`).

**Next:** Phase 2 on branch `phase-2` from `phase-1`: the fake judge, scoring, ranking, calibration and
canonical JSON (E-24 to E-36).
