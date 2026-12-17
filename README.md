# persona-lab

The Synthetic Persona Message Tester: a deterministic Python command-line tool that scores marketing message
variants (email subject lines, ad copy, landing-page headlines) against synthetic personas. It gives every
score the reasons that add up to it, ranks the variants for each persona with ties shown as ties, and writes
a static HTML report in which every number names its source.

## Scope and honesty

> **Status: built (Phase 4 of 4). Demo script written; exec brief published 2026-12-11, private (D-020); LinkedIn drafts not yet written.** The spec is [`docs/persona-lab/PRD.md`](docs/persona-lab/PRD.md);
> the build plan is [`docs/persona-lab/IMPLEMENTATION_PLAN.md`](docs/persona-lab/IMPLEMENTATION_PLAN.md);
> the walk-through is [`docs/DEMO.md`](docs/DEMO.md).
>
> **Synthetic personas are not real customers.** Results describe invented messages scored against invented
> personas under a fixed rubric. They are not a substitute for testing with real people.
>
> **Synthetic data only.** Fernhollow Systems and its product Tillwise are invented, as is every persona,
> message and label.
>
> **No model call.** The judge is a fake model that replays hand-written fixture responses, or a fixed
> template when none is recorded. No API key, no network.
>
> **Calibration uses synthetic labels only.** The labels and the judge's fixture responses were written by the
> same author, so agreement between them is not evidence about real reviewers.
>
> **Illustrative values.** Channel length limits and score weights were made up for the examples. None is a
> recommendation or a platform's real limit. **Not deployed.**

A Lab Intelligence build-log project by Shane LaBounty, written as a portfolio piece. Its siblings are
[scorebook](https://github.com/shanelabountyai/scorebook) (explainable lead scoring) and
[Yardstick](https://github.com/shanelabountyai/yardstick) (answer quality).

## At a glance

| | |
|---|---|
| **Who it is for** | A content marketer choosing which variant to put in front of which audience before a real test. A marketing-ops reviewer who wants a check that gives the same answer every time and runs in CI. A brand or legal reviewer looking for banned terms, unsubstantiated claims and missing disclaimers |
| **What was decided** | Rubric checks are pure functions and the rubric is a data file. Reading level is ARI in integer arithmetic. Terms match whole words only. Blocked variants rank last. Ties use competition ranking and are never broken. A missing judge response falls back to a labelled neutral rating. Every call is a row in [`DECISIONS.md`](docs/persona-lab/DECISIONS.md) |
| **What was left out** | Any real model call, real audience data, predicted lift or conversion figures, statistical significance, stemming or other NLP, generating variants, hosting (PRD section 14) |
| **The complete journey** | Personas, variants and a rubric go in as YAML. Each variant is checked against each persona on its channels; a fake judge adds a rating from fixtures. `score` writes canonical JSON, `calibrate` compares the judge with synthetic labels, and `report` writes one static HTML page |
| **Why someone comes back in week three** | Design intent, not usage: when the copy is rewritten or a new banned term is added to the rubric, re-running shows exactly which variants moved and why, and stale judge responses are flagged |
| **Design** | Python 3.12, no randomness, no clock, no network; byte-identical output for the same inputs. Worked examples in the PRD, derived by hand, become golden tests |

## Licence

MIT. See `LICENSE`.
