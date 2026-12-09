# persona-lab: implementation plan

Five phases, 0 to 4. Each phase is one branch, one draft pull request and one stop for Shane's OK. Nothing is
deployed in any phase, and all data is synthetic in every phase. The spec is `PRD.md`; decisions are
`DECISIONS.md`.

## Rules for every phase

- Branch `kickoff` for Phase 0, then `phase-N`, each cut from the previous one. Draft pull requests stacked on
  each other (`kickoff` → `main`, `phase-1` → `kickoff`, …). Never merge (D-001), never force-push, never push
  `main`.
- Gates: `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy` (strict),
  `uv run pytest`. All green before the pull request is updated. A failing gate is fixed or reported, never
  loosened.
- Once a worked example (PRD 12) or an acceptance criterion (PRD 13) is green, it stays green in every later
  phase.
- Each phase starts from its `PHASE-N-PLAN.md`, written at the previous gate, and ends by updating `NEXT.md`.
- New judgment calls are new rows in `DECISIONS.md` and in the pull request body. No dependency is added and
  no pin is changed without a row.

## Phase 0: scaffold (branch `kickoff`)

**Goal.** A repository where the gate runs.

**Deliverables.** `pyproject.toml` (sibling pins, D-002), `uv.lock`, `.gitignore`, `LICENSE`,
`.github/workflows/ci.yml` (D-003), `src/persona_lab/` with a typer CLI stub (`version`), `tests/test_cli.py`,
`tests/test_scaffold.py` (a first form of PL-04: no network, randomness, time or environment module in
`src/`), `fixtures/README.md`.

**Exit criteria.**

- E0-1. The five gate commands exit 0 locally, with their output recorded in `NEXT.md`.
- E0-2. CI is green on the draft pull request "persona-lab: PRD, kickoff kit, Phase 0 scaffold, Phase 1 plan".
- E0-3. `uv run persona-lab version` prints the version and the synthetic-personas statement.
- E0-4. No scoring code exists.
- E0-5. `PHASE-1-PLAN.md` written. Stop.

## Phase 1: pure checks and golden fixtures (branch `phase-1`)

**Goal.** Every rubric check of PRD 5 and 6 as a pure function, built against golden cases from the PRD.

**Deliverables.** Strict loaders and models for personas, variant sets and the rubric (PRD 4.1 to 4.3);
tokens, term match, length, sentences and letters (PRD 5); the seven checks with their reasons and sources
(PRD 6); `persona-lab check`; `fixtures/personas/` (three), `fixtures/variants/`, `fixtures/rubric.yaml`,
`fixtures/invalid/`, golden cases for E-01 to E-23; property tests where they come naturally (token and match
invariants, length under whitespace, monotone reading points, objection floor).

**Exit criteria.**

- E1-1. CI is green on the draft pull request "persona-lab Phase 1: pure checks and golden fixtures" →
  `kickoff`.
- E1-2. E-01 to E-23 reproduced by golden tests with no expected value edited, or each edit explained in a
  `DECISIONS.md` row and a PRD fix in the same pull request.
- E1-3. PL-09 (invalid input exits 2 and names the file and key) tested for each loader.
- E1-4. No judge, total or ranking code yet.
- E1-5. `PHASE-2-PLAN.md` written. Stop.

## Phase 2: judge, scoring, ranking and calibration (branch `phase-2`)

**Goal.** Whole scores, rankings and calibration as canonical JSON.

**Deliverables.** The `Judge` protocol and `FakeJudge` with the prompt hash and the template fallback (PRD 7);
judge fixtures and calibration labels; pairs, totals, blocked and competition ranking (PRD 8); calibration
(PRD 9); `persona-lab score` and `calibrate`; canonical JSON; golden tests for E-24 to E-36.

**Exit criteria.**

- E2-1. CI green. E-24 to E-36 reproduced by golden tests.
- E2-2. PL-02, PL-03 (property test over shuffled inputs), PL-04 (sockets disabled), PL-05, PL-06 and PL-08
  each named by a test.
- E2-3. The synthetic-personas statement is in the terminal output and the JSON (part of PL-07).
- E2-4. `PHASE-3-PLAN.md` written. Stop.

## Phase 3: static HTML report (branch `phase-3`)

**Goal.** One static HTML page, with no script, in which every number names its source.

**Deliverables.** `persona-lab report`; the `num(value, source)` and `table` pattern from scorebook's
`html.py`; banner, inputs and hashes, per-persona comparison tables with tied and blocked markers, per-pair
reasons, calibration and how-to-read sections (PRD 10); a colour-contrast test; an example report from the
fixtures under `examples/`, checked in CI for drift.

**Exit criteria.**

- E3-1. CI green, including the example-drift check.
- E3-2. Every number in the page carries a `data-source` (a test parses the page).
- E3-3. PL-07 complete (HTML and README) and PL-11 (the wording test) green.
- E3-4. The report is byte-identical across two runs.
- E3-5. `PHASE-4-PLAN.md` written. Stop.

## Phase 4: demo and closeout (branch `phase-4`)

**Goal.** The project is legible to someone who is not Shane.

**Deliverables.** `docs/DEMO.md` with every command run once; the exec brief ("persona-lab in Brief"); the
LinkedIn drafts in the Lab Intelligence Ledger; the cost review (nothing deployed, no cron, no model key:
expected to be all "none"); `docs/RELEASE_NOTES.md` recording every artifact URL; a final README pass.

**Exit criteria.**

- E4-1. CI green.
- E4-2. Every command in `docs/DEMO.md` was run, with the output recorded.
- E4-3. All four closure deliverables exist and their URLs are in the repo.
- E4-4. A check that the invented names are not real ones (PRD 15) is done or listed as not verified.
- E4-5. Stop.
