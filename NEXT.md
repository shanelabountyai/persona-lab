# NEXT: persona-lab

## ▶ 2026-12-14: Phase 5 step 4 done on `phase-5` (brief refresh). Phase 5 complete.

"persona-lab in Brief" republished at the same URL (https://claude.ai/artifact/VoF2TELLrQ45HLo4iRWgG1, version 3)
with `ranking.png` and `blocked.png` re-taken from the restyled `examples/report.html` (Playwright, Chromium,
1440px, 2x). The ranking shot hides the Inputs section so the banner sits over the ranking, as the old shot did;
the page itself is unchanged. Image sizes and alt text updated; no brief text changed. All three Phase 5
artifact URLs are in `docs/RELEASE_NOTES.md`.

**Gate, local:** ruff check clean, ruff format 38 files formatted, mypy no issues (23 files), pytest 111 passed. Only docs changed.

- You: review draft PR #9 (`phase-5`). Claude never merges (D-001).
- Still open from closure (E4-3): say go for the LinkedIn drafts into the Ledger; web-search Fernhollow Systems and
  Tillwise for real-name clashes (D-012); share the brief from its Share menu when ready.

## ▶ 2026-12-14: Phase 5 step 3 done on `phase-5` (report restyle)

`report.py` and `html.py` now follow the mockups: a full-width banner over a 72rem column, one card per persona,
a Status column with `tied` / `blocked` badges, the reason row that blocks tinted, numbers right-aligned, and the
brief's 8 colour pairs (all in `PALETTE`, all at least 4.5:1). Every table scrolls inside its own box, so the page
is exactly as wide as the window: measured with Playwright at 390, 1400 and 1440 (scrollWidth 390, 1400, 1440).
`examples/report.html` was regenerated, and the drift test passes on it. Only the styling changed: `data-source`,
escaping and byte-identical output are as before.

**Gate, local:** ruff check clean, ruff format 38 files formatted, mypy no issues (23 files), pytest 111 passed.

**CI:** both checks passed on draft PR #9 (https://github.com/shanelabountyai/persona-lab/pull/9).

**Not verified:** browsers other than Chromium (the blocking
row's tint uses CSS `:has()`; without it the row is untinted, but the detail still says "the variant is blocked").

- Next: step 4. Re-take `ranking.png` and `blocked.png` from the restyled page and republish "persona-lab in
  Brief" at the same URL (https://claude.ai/artifact/VoF2TELLrQ45HLo4iRWgG1), then put the URLs in
  `docs/RELEASE_NOTES.md`.
- You: look at the draft pull request for `phase-5`. Claude never merges (D-001).

## ▶ 2026-12-14: Phase 5 step 2 done on `phase-5` (mockups)

"persona-lab Screens" (Design canvas, private): https://claude.ai/artifact/AaHe4Jxixm6JrarWZUZckY
Two boards with real numbers from `examples/results.json`: the report at laptop width (1440px: banner, inputs,
the cafe-owner ranking with the Status column, E4's reasons table with the blocked row marked, calibration, how
to read) and at phone width (390px: tables scroll inside their own box). The brief's three defaults were taken
on your "go" (D-022). No code changed; gate not re-run.

Mockup shortcuts (not on the real page): the phone board shows 2 of 9 input rows and 5 of E4's 9 reasons with
one source each; only one persona is drawn on each board.

- You: look at both boards and say go (or what to change) for step 3, the restyle of `report.py` / `html.py`.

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
