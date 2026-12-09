# persona-lab Phase 3 plan: static HTML report

Branch `phase-3`, cut from `phase-2`. Draft pull request → `phase-2`. Never merged by Claude (D-001). Nothing
is deployed and all data is synthetic. Starts only after Shane's OK.

## Goal

`persona-lab report --results results.json --out out/report.html`: one static HTML file, with no script and
no external request, in which every number names its source (PRD 10).

## Modules (`src/persona_lab/`)

| Module | Contents |
|---|---|
| `html.py` | scorebook's pattern, re-written here (persona-lab imports neither sibling): `num(value, source)` renders an integer in a `<span data-source="...">`; `table(head, rows)`; every text value through `html.escape`. Inline CSS only |
| `report.py` | Reads the results JSON (the only input) and renders the six sections of PRD 10: banner with the synthetic-personas statement; inputs with hashes; per-persona comparison table (rank, tied, blocked, total, one column per check, judge origin) plus the "not scored for this persona" list and the tie note; per-pair reasons with points, detail and sources; calibration labelled synthetic labels only, with the caveat; how to read this page and what it does not show |
| `cli.py` | `report --results FILE --out FILE`. A results file that is not persona-lab JSON is an input error (exit 2, nothing written) |

The report renders from the JSON alone, so it can never disagree with `score`.

## Fixtures and examples

- `examples/results.json` and `examples/report.html`, generated from the shipped fixtures. A test regenerates
  both and fails on any difference (the drift check, E3-1).

## Tests

- E-36 extended to the HTML: shuffled inputs give a byte-identical page.
- E3-2: a test parses the page (`html.parser`, standard library) and finds a `data-source` on every number.
- E3-4: two runs give identical bytes.
- No `<script`, no `http://` or `https://` URL in `src=`/`href=` (PL-04 for the page).
- Colour contrast: each text and background pair in the inline CSS has a WCAG contrast ratio of at least 4.5
  to 1, computed in integer arithmetic where possible.
- PL-07: the statement is in the HTML and the README. PL-11: the wording test over docs, fixtures and the
  generated report, with the exact-line allowlist.

## Open questions to settle at the start of Phase 3

None known. Visual style follows scorebook's report unless Shane says otherwise.

## Exit criteria

E3-1 to E3-5 of `IMPLEMENTATION_PLAN.md`. Then write `PHASE-4-PLAN.md` and stop.
