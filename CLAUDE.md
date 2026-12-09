# persona-lab: rules for Claude Code

persona-lab is the Synthetic Persona Message Tester: a deterministic Python command-line tool that scores
marketing message variants (email subject lines, ad copy, landing-page headlines) against synthetic personas.
It uses pure rubric checks and a judge behind a fake model, gives every score its reasons and sources, ranks
the variants for each persona with honest ties, checks the judge against a small hand-labelled set, and writes
a static HTML report. A Lab Intelligence build-log project by Shane LaBounty, written as a portfolio piece.
Read these before doing anything:

1. `NEXT.md`: where the project is and what to do next.
2. `docs/persona-lab/PRD.md`: the spec, the acceptance criteria (PL-01 to PL-11) and the worked examples
   (E-01 onward).
3. `docs/persona-lab/DECISIONS.md`: decisions in force (D-001 onward). It outranks the PRD where they differ.
4. `docs/persona-lab/IMPLEMENTATION_PLAN.md` and the plan for the current phase (`PHASE-N-PLAN.md`).
5. `fixtures/README.md`: the fixture and golden case format.

## Honesty rules (never break these)

- **Synthetic personas are not real customers.** Results describe invented messages scored against invented
  personas under a fixed rubric. They are not a substitute for testing with real people. Say so wherever
  results appear: terminal, JSON, HTML, README, pull request.
- **Synthetic data only.** Fernhollow Systems and its product Tillwise are invented (D-012). Every persona,
  message, evidence note and label is invented. Addresses are under `example.com`. Never read any real
  account, CRM, ad platform or analytics tool.
- **No network, ever.** The package opens no connection, reads no environment variable and calls no API. The
  judge is a fake model that replays fixture responses or a fixed template (PRD 7, D-009). No real model call,
  no API key, no `.env` file, no connector: not locally, not in CI, not in a test.
- **Not deployed.** Never write that persona-lab is live, launched or in production, or that it has customers
  or users. Never deploy it, host it or create an account for it.
- **No invented numbers.** No statistics, lift figures, conversion rates, benchmarks or testimonials. A number
  in this repository is computed by code here, derived by hand in the PRD and labelled as such, or labelled
  illustrative. Channel limits and weights are illustrative.
- **Calibration uses synthetic labels only**, and says so wherever it appears. The labels and the fixture
  responses share an author, so agreement is not evidence about real reviewers (PRD 9).
- Never name PMI. Never use a "26 to 3" figure.
- Report what happened. If a test fails or a step was skipped, say so with the output. "Not verified" is a
  normal section of every pull request.

## Engineering rules

- Python 3.12, `src/` layout, uv, pydantic v2, typer, pyyaml, pytest, hypothesis, ruff, mypy `--strict`.
  Versions are pinned in `pyproject.toml`, copied from scorebook and yardstick (D-002). Do not bump a pin or
  add a dependency without a `DECISIONS.md` row.
- **Integers only.** Scores, points, grades, counts and ratings are integers. A percentage is `k of n` plus
  `floor(100 * k / n)`. No float in any result.
- **Deterministic.** No randomness, clock or environment variable in `src/`. Iterate in a defined order
  (personas and variants by id, terms in file order, reasons in the fixed check order of PRD 8). The order of
  input files and list entries never matters. The same inputs give byte-identical JSON and HTML. The output
  carries input hashes, never a timestamp.
- **The rubric is data.** No word list, limit or weight in `src/`. They belong in `fixtures/rubric.yaml`.
- **The reasons add up.** Every total equals the sum of its reasons' points, and every reason names at least
  one `<file>#<key>` source (PL-02). Never ship a score without its reasons.
- **Ties stay ties.** Competition ranking (D-008). No hidden key ever breaks a tie.
- The worked examples in PRD section 12 are a contract. If code and a worked example disagree, stop and work
  out which is wrong. If the PRD is wrong, fix it in the same pull request, add a `DECISIONS.md` row saying
  what changed and why, and say so in the pull request body. Never edit an expected value just to make a test
  pass.
- Gates before any pull request update: `uv sync --locked`, `uv run ruff check .`,
  `uv run ruff format --check .`, `uv run mypy`, `uv run pytest`. If a gate fails, fix the cause or stop and
  report. Never loosen a gate, skip a test or delete an assertion to get green.

## Working rules

- **Draft pull requests only; never merge (D-001).** One branch per step, each cut from the previous one, and
  the pull requests stacked (`kickoff` → `main`, `phase-1` → `kickoff`, `phase-N` → `phase-N-1`). Never push
  `main` (the one empty root commit of D-004 was the only exception). Never force-push.
- When a decision is needed and Shane is at the keyboard, ask, with the recommendation first. When he is not:
  take the most reasonable option, add the next numbered row to `docs/persona-lab/DECISIONS.md` (problem,
  options, decision, how to change it), repeat it in the pull request body, and keep going. Rows are never
  edited, renumbered or deleted; a reversed decision gets a new row naming the old one.
- Stay inside the current phase. Write the next phase's plan at the gate and stop for Shane's OK.
- **Decisions made in chat:** when Shane decides something outside this repo, record it in `DECISIONS.md`
  (who, when, the options) before building on it. A question already answered there is not asked again.
- Small commits that name their files (never `git add -A`).
- Update `NEXT.md` at the end of every run: what was built, gate results with real output, what is open, and
  Shane's hand steps, each starting "You:".
- Plain language in docs and pull requests. Say what a thing does, then how.

## Cross-repo rules (Shane's, all build-log repos)

- persona-lab calls no connector. GitHub through the `gh` CLI is the only outside service a session touches.
- LLM-shaped steps use a fake model and a template fallback, never an API key.
- No invented numbers, metrics or testimonials. Briefs and pull requests carry an "At a glance" block: who it
  is for, what was decided and what was left out, the complete journey, why someone comes back in week three,
  and design.
- Build-log repos are public. persona-lab is public on GitHub.

## How persona-lab fits with its siblings

[scorebook](https://github.com/shanelabountyai/scorebook) explains lead scores.
[Yardstick](https://github.com/shanelabountyai/yardstick) measures answer quality. persona-lab borrows
scorebook's static report (every number names its source) and yardstick's recorded-judge pattern. It shares
their toolchain and imports neither.
