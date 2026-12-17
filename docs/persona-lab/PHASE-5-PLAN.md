# persona-lab Phase 5 plan: design brief, mockups, report restyle

Branch `phase-5`, cut from `phase-4`. Draft pull request → `phase-4`. Never merged by Claude (D-001). Nothing
is deployed and all data is synthetic. Added by D-021 (Shane, 2026-12-11).

## Goal

The report page, the project's one screen, is designed on purpose rather than left at bare styling, and the
brief's screenshots show the designed page.

## Steps

| # | Item | Notes |
|---|---|---|
| 1 | Design brief | A Claude Doc, "persona-lab Design Brief", matching the optbook Design Brief pattern: who reads the page (the three roles of PRD 2), what they look for first, the constraints below, tone, type, colour, layout of each of the six PRD 10 sections, and the narrow-screen behaviour. Needs Shane's review before step 2 |
| 2 | Mockups | A Design artifact, "persona-lab Screens": the banner and inputs, one persona's ranking, one reasons table (the blocked E4), calibration, at laptop and phone width. Real numbers from `examples/results.json`, never invented. Needs Shane's pick before step 3 |
| 3 | Restyle | Change `html.py` / `report.py` styling only. Regenerate `examples/report.html`; the drift test must then pass on the new file |
| 4 | Brief refresh | Re-take `ranking.png` and `blocked.png` from the restyled page and republish "persona-lab in Brief" at the same URL |

## Constraints the design must keep (tests already enforce them)

- No script and no external request: **no web fonts**, system font stacks only, no remote images.
- Every colour pair passes the WCAG contrast test in `tests/test_report.py`.
- Every number keeps its `data-source`; escaping unchanged; byte-identical output for the same inputs.
- The synthetic-personas banner stays at the top of the page.
- PL-11 wording rules apply to any new text.
- Fix the ranking table overflow (about 60px past the 68rem column at 1400px); tables scroll inside their own
  wrapper on a phone.

## Exit criteria

Gate green (ruff, format, mypy, pytest), CI green, the brief republished with the new screenshots, URLs in
`docs/RELEASE_NOTES.md`. Then stop.
