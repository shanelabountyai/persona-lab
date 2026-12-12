# NEXT: persona-lab

## ▶ 2026-12-12: five-lens must-fixes on `fix/five-lens-must-fixes`, draft pull request → `phase-4` (unattended cloud run)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers.

**Base:** `phase-4` at 10163f7 (the stored prompt said 2ea44e3; D-021 and the Phase 5 plan had landed since). D-024.

**Fixed (4 of 4 must-fixes from `docs/reviews/five-lens-2026-12-11.md`):**

1. Brief: the three claims corrected in the published brief, same URL, version 2 (D-025). Also from item 6: the
   finance-lead table notes 4 of 5 judge ratings are the neutral default; "Nineteen numbered decisions" removed.
2. `report` validates the results JSON strictly and renders the statement, tie note and caveat from constants (D-022).
3. `check` validates the judge prompt, responses and labels like `score` (D-023); DEMO.md updated.
4. PL-04 sockets-disabled test now runs `report` too, and fails if a command is added without it.

**SHOULD-FIXes done:** item 9 (doc status lines) and item 10 (`--out <dir>`, `*.yml`, unhashable key exit 2). Left:
5, 6 (rest), 7, 8, 11, 12 and NICE 13 to 16 (D-026).

**Gate, cloud session:** `uv sync --locked` OK; ruff check "All checks passed!"; ruff format "38 files already
formatted"; mypy "Success: no issues found in 23 source files"; pytest "135 passed" (111 before). With the old
`src/`, 22 of the new tests fail (checked by stashing the source changes).

**Not verified:** the corrected brief was not viewed in a browser; the brief's figure "111 automated checks"
describes `phase-4` and becomes 135 if this PR merges; DEMO.md commands other than `check` were not re-run.

**Open:**

- You: review the draft PR into `phase-4` and the brief's version 2; the holds on #3 and #4 stay until you do.
- You: decide review items 1, 7 and 8 under "Decisions for Shane" (merge policy vs D-001, judge scale, E4-3).
- Earlier hand steps below (share the brief, LinkedIn go, real-name check) still stand.

## ▶ 2026-12-09: Phase 4 built on `phase-4`, draft pull request → `phase-3` (local session)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers.

**Built:** `docs/DEMO.md` (every command run, output recorded, E4-2), `docs/RELEASE_NOTES.md` (closure table,
cost review, not-verified list), README status pass, D-018 (exec brief and Ledger left as hand steps), D-019
(cost review: nothing runs, nothing bills). Two statement lines added to `tests/pl11_allowlist.txt`.

**Gate, local:** ruff check clean, ruff format 37 files formatted, mypy no issues (23 files), pytest 111 passed.

**Not verified:** invented names (E4-4) not checked against real names (needs web search); report not opened in
a browser; `open out/report.html` step of the demo not run.

**Open (E4-3 is not met until these exist):**

- Done 2026-12-11: "persona-lab in Brief" published at https://claude.ai/artifact/VoF2TELLrQ45HLo4iRWgG1 (private). You: read it, then share it from its Share menu.
- You: say go to draft the LinkedIn posts into the Ledger (mine the defects found and the hardest bug).
- You: web-search Fernhollow Systems and Tillwise for real-name clashes (D-012).
- You: review PRs #1 to #5 and D-016 to D-019. Claude never merges (D-001).

**Phase 5 added (D-021):** design brief, mockups and report restyle, plan in `docs/persona-lab/PHASE-5-PLAN.md`. Start on branch `phase-5` from `phase-4` with step 1 (the design brief Doc).

**Next:** closure items above, then stop (E4-5). Not safe to call the project closed until they exist.
