# NEXT: persona-lab

## ▶ 2026-12-12: Phase 5 step 1 done on `phase-5` (design brief)

"persona-lab Design Brief" (Claude Doc, private): https://claude.ai/artifact/AsSwv83ffHxnV2h2sPjFaD
Readers, constraints (mapped to tests), type, a 7-pair palette (contrast computed with the test's formula),
layout of the six PRD 10 sections, phone behaviour and the overflow fix. No code changed; gate not re-run.

- You: review the brief and answer its three open questions (defaults: Status column, 72rem column, light only).
- Next: step 2, the "persona-lab Screens" Design artifact, after your OK on the brief.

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
