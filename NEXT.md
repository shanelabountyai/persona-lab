# NEXT: persona-lab

## ▶ 2026-12-08: Phase 0 scaffold on `kickoff`, draft pull request open (local session)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers.

**Done:**

- PRD with 36 worked examples. All eleven questions answered with the recommended default (D-002 to D-012).
- Kickoff kit: `CLAUDE.md`, `README.md`, `DECISIONS.md`, `IMPLEMENTATION_PLAN.md`.
- Phase 0 scaffold: sibling pins, `persona-lab version`, 7 tests.
- One empty root commit pushed to `main` (D-004). Everything else is on `kickoff`.
- `.gitignore` adds `.env` and `.env*.local` to scorebook's list.

**Gate, local, before push:** `uv sync --locked`, `ruff check` ("All checks passed!"), `ruff format --check`
("12 files already formatted"), `mypy` ("Success: no issues found in 5 source files") and `pytest`
("7 passed in 0.69s") all exit 0.

**Open:** CI on the draft pull request.

**You:**

- You: review the draft pull request, then say go for step 4.

**Next:** step 4.

1. Write `docs/persona-lab/PHASE-1-PLAN.md` on `kickoff`. It defines the golden case format.
2. Cut `phase-1` from `kickoff`.
3. Build the Phase 1 checks and golden fixtures (E-01 to E-23).
4. Open the draft pull request "persona-lab Phase 1: pure checks and golden fixtures" → `kickoff`.
