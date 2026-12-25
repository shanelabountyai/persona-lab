# NEXT: persona-lab

## ▶ 2026-12-24: independent review of PR #11 on `closure-e4-3` (unattended cloud run)

Nothing is deployed. All data is synthetic. A fresh reviewer read the diff, the PR body and CLAUDE.md.

**Built:** 2 docs-only commits. `9af1cab` makes 8 wording fixes in `LINKEDIN-DRAFTS.md`: the byline drops a job
title the repo does not show; the name note matches what the drafts say; draft B names the judge's template
fallback and describes PL-11 as an allowlist test; draft A's question says "highest-scoring", not
"strongest-performing"; Ledger post numbers and figures are marked as not checked here. D-036 is the second
commit (below). No code, test, fixture or golden value changed.

**Decided:** D-036 (fix wording only, leave D-034 and D-035 unedited). It records that D-035 is pending you
(no option taken), that the D-035 search does not name the search tool or what the "stored copy" was, that it
is not a trademark search or legal advice, and that the chosen name should be searched again, including in a
trademark register, before the rename run.

**Gate, cloud session, branch head after the fixes:** `uv sync --locked` 0; ruff check "All checks passed!";
ruff format "41 files already formatted"; mypy "Success: no issues found in 24 source files"; pytest
"154 passed". CI: see the PR comment.

**Open:** the PR body puts one paragraph before its At a glance block, and its Fernhollow bullet leaves out
the "Fernhill SCADA" near hit (not edited by this run). D-035 still carries the Tillwise price. Everything
under 2026-12-20 below is still open.

- You: read the Dec 24 review comment on PR #11, then decide D-035 (rename Tillwise or not) and E4-3 (D-034).
  If the drafts are fine as material, mark the PR ready and merge it; D-001 keeps the merge loop and Claude
  from merging it.

## 2026-12-20: closure item E4-3 prep on `closure-e4-3` (unattended cloud run)

Nothing is deployed. All data is synthetic. E4-3 (review item 8) stays Shane's decision: this run only prepares
the material. Review items 1 and 7 were not touched. Cut from `main` at a9614dd.

**Built:**

- `docs/persona-lab/LINKEDIN-DRAFTS.md`: 4 harvested angles, each with its command output and source passage.
  Two are drafted: A, a blocked message ranked last although it scores 60 against 40 (`persona-lab score`); B,
  the tool states that its personas are invented before anything else. The other two are unused: C duplicates
  Ledger posts #135 and #140; D waits on D-030. Nothing was added to the Ledger, which was read only.
- D-034 (for Shane): the drafts and how to act on them.
- D-035 (for Shane): the real-name check. **"Fernhollow Systems": no real company or product found.
  "Tillwise": a real Shopify app (Pokit Apps, till cash reconciliation, listing date 2026-09-16).**
  Recommendation: keep Fernhollow Systems and rename Tillwise to "Ovenlark" (searched the same way, nothing
  found). "Larderly" is the weaker second candidate. Nothing was renamed.

**Gate, cloud session, on `main` before the change:** `uv sync --locked` 0; ruff check "All checks passed!";
ruff format "40 files already formatted"; mypy "Success: no issues found in 24 source files"; pytest
"154 passed". Branch head: see the PR. `persona-lab check`, `score` and `calibrate` ran as in DEMO.md, and the
`score` output was byte-identical to `examples/results.json`.

**Not verified:** any trademark register (a web search is not a trademark search); the Shopify listing was read
from a stored copy dated 2026-11-26; CI on the new PR.

**Open:**

- You: decide E4-3. Say go on draft A and/or B for the Ledger, edit them, or drop the LinkedIn part with a D-row (D-034).
- You: decide D-035: keep both names, rename Tillwise (recommended: Ovenlark), or rename both. A rename is a
  separate run: it touches fixtures, judge-reply hashes (D-014), examples, docs and the published brief.
- `docs/RELEASE_NOTES.md` still says the names were not checked. Update it when D-035 is decided.
- You: review the draft PR "persona-lab closure E4-3: LinkedIn drafts and name check". Claude never merges (D-001).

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
on your "go" (D-032). No code changed; gate not re-run.

Mockup shortcuts (not on the real page): the phone board shows 2 of 9 input rows and 5 of E4's 9 reasons with
one source each; only one persona is drawn on each board.

- You: look at both boards and say go (or what to change) for step 3, the restyle of `report.py` / `html.py`.

## ▶ 2026-12-12: Phase 5 step 1 done on `phase-5` (design brief)

"persona-lab Design Brief" (Claude Doc, private): https://claude.ai/artifact/AsSwv83ffHxnV2h2sPjFaD
Readers, constraints (mapped to tests), type, a 7-pair palette (contrast computed with the test's formula),
layout of the six PRD 10 sections, phone behaviour and the overflow fix. No code changed; gate not re-run.

- You: review the brief and answer its three open questions (defaults: Status column, 72rem column, light only).
- Next: step 2, the "persona-lab Screens" Design artifact, after your OK on the brief.

## ▶ 2026-12-14: five-lens SHOULD-FIXes 6 (rest), 8 and 11 on `fix/five-lens-should-fixes-2026-12-14`, draft pull request → `fix/five-lens-must-fixes` (unattended cloud run)

Nothing is deployed. All data is synthetic. Synthetic personas are not real customers. Calibration uses
synthetic labels only.

**Base (D-027):** PR #7 was not merged, so this branch is cut from its head 08a388c and the PR is stacked on #7.
Tests and docs only: no file under `src/` or `fixtures/` changed, and no score, rank or expected value moved.

**Built:**

- **Item 11 (D-028):** `tests/pl11_allowlist.txt` is now one row per allowed occurrence, `<path>\t<line>`,
  counted (14 rows). A copy of an allowed line in another file, or a second copy in its own file, fails. In
  `examples/` a line passes only if the word is gone once the full statement is removed. A test probes all three
  on a copy of the scanned tree.
- **Item 8 (D-029):** `tests/test_regressions.py`: claim blocking and per-term substantiation through `score`
  (none, one of two, blank evidence, all backed), per-term evidence in `claims`, the reading boundary, one match
  per spelling. `tests/test_report.py`: a real E-36 HTML test (inputs copied in reverse order give the
  checked-in `report.html`); every hex colour in any property and form must be listed; the border `#767676` at
  3:1. `tests/test_scaffold.py`: a scan for `__import__`, `importlib`, `exec`, `eval`, `compile`, `environ`,
  `getenv`, `from os import …` and forbidden module names as strings, with a test per bypass.
- **Mutation probe, this run's own 17 mutants of `scoring.py` and `checks.py`:** before, 4 survived (M-e blank
  evidence, M-f per-term evidence, M-k reading boundary, M-q one match per spelling); after, 1 (M-k, which gives
  the same points: an equivalent mutant).
- **Item 6 (D-030), not built here:** the remaining wording is only in the published exec brief, and this run
  calls no connector. Suggested edits for you are below.

**Gate, cloud session (same commands as `ci.yml`):** `uv sync --locked` "Resolved 28 packages in 1ms";
ruff check "All checks passed!"; ruff format "39 files already formatted"; mypy "Success: no issues found in 24
source files"; pytest "154 passed in 3.08s" (135 on #7).

**Not verified:** CI on the new PR; the brief itself (not opened); the review's own mutant list (not in its
file, so this run used its own); E-36 HTML under other hash seeds (one run).

**Open:**

- You: review the draft PR (stacked on #7; it merges after #7).
- You: in the brief "persona-lab in Brief", (1) where L1 is called "clean", say what it scored instead: 0 of 15
  reading and 0 of 10 length for both personas that see it (`examples/results.json`); (2) cut "general brand
  and legal review practice" and "usually means…", or mark them as the rubric's illustrative assumptions
  (`fixtures/rubric.yaml` line 1 says the rubric was made up for the examples). Or tell a run it may edit it.
- Earlier hand steps below still stand.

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
