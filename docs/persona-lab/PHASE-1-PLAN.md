# persona-lab Phase 1 plan: pure checks and golden fixtures

Branch `phase-1`, cut from `kickoff`. Draft pull request "persona-lab Phase 1: pure checks and golden
fixtures" → `kickoff`. Never merged by Claude (D-001). Nothing is deployed and all data is synthetic.

## Goal

Every text primitive (PRD 5) and every rubric check (PRD 6) as a pure function. Each is built against golden
cases transcribed from PRD 12 (E-01 to E-23) before the code exists, so the code is held to the hand-derived
values and not the other way round.

## Modules (`src/persona_lab/`)

| Module | Contents |
|---|---|
| `errors.py` | `InputError(path, key, message)`, which prints as `<path>: <key>: <message>` |
| `text.py` | `tokens`, `matches`, `length`, `sentences`, `letters` (PRD 5) |
| `models.py` | pydantic v2 models: `Persona`, `Objection`, `Variant`, `VariantSet`, `Rubric`, `Disclaimer`, `Weights`. They use strict types (no `"7"` → 7), `extra="forbid"` and are frozen. Each loaded object remembers the file it came from, for sources |
| `load.py` | The YAML loader, which rejects duplicate keys and NFC-normalises every string. It provides `load_persona`, `load_personas(dir)`, `load_variant_set`, `load_variants(dir)` and `load_rubric`. Personas are sorted by id and variants by id. A persona's id must equal its file stem, and variant ids must be unique across sets |
| `checks.py` | `Reason(check, points, max_points, detail, sources, data)` and the eight scoring functions: `reading`, `length`, `banned`, `claims`, `disclaimer`, `jargon_clear`, `vocabulary`, `objections` |
| `cli.py` | Adds `persona-lab check [--personas DIR] [--variants DIR] [--rubric FILE]`. It prints the synthetic-personas statement and the counts; exit 0, or exit 2 with the `InputError` on stderr |

No total, judge, ranking or JSON output in this phase (E1-4).

### Validation (PRD 4) enforced at load

- Persona: `goals` 1 to 10, `channels` a non-empty unique subset of {email, ad, landing},
  `reading_level_max` 0 to 20, `vocabulary` 0 to 50, `objections` 1 to 10 with unique ids and non-empty
  `keywords`.
- Variant: `text` has at least one token; `channel` is valid; `substantiation` maps strings to strings.
- Rubric: all three channel limits are positive; weights are non-negative.
- Every term in every list has at least one token.

### Sources

Each reason lists `<file>#<key>` sources, sorted. Examples: `fixtures/personas/cafe-owner.yaml#reading_level_max`,
`fixtures/rubric.yaml#weights.reading`, `fixtures/variants/spring-email.yaml#variants.E1.text`.

## Golden case format (`fixtures/cases/E-NN.yaml`)

```yaml
id: E-15
title: ARI grade of a one-sentence headline
cases:
  - check: reading               # tokens | match | length | reading | banned | claims | disclaimer
                                 # | jargon_clear | vocabulary | objections
    persona: cafe-owner          # a fixtures/personas id, for persona-dependent checks
    variant:                     # the PRD 4.2 variant shape; id and channel default to X and email
      text: "Your weekend rush, forecast"
    expect:                      # points, plus any key of the reason's data
      points: 10
      grade: 8
      n: 3061
```

`tokens` cases take `text` and expect `tokens`; `match` cases take `term` and `text` and expect `match`. Every
case is checked against the shipped `fixtures/rubric.yaml`. `tests/test_golden.py` runs every file and fails
if any of E-01 to E-23 is missing.

## Fixtures

- `fixtures/personas/`: `cafe-owner`, `ops-manager` and `finance-lead`, exactly as PRD 4.1.
- `fixtures/rubric.yaml`: exactly as PRD 4.3.
- `fixtures/variants/spring-email.yaml`: E1 to E4 of PRD 12. `fixtures/variants/landing.yaml`: L1, the
  E-17 sentence, for the landing channel.
- `fixtures/invalid/`: one file per loader error, each named for the error it raises.

## Tests

- `test_golden.py`: E-01 to E-23 (E1-2).
- `test_load.py`: each `fixtures/invalid/` file raises an `InputError` naming its file and key, and the shipped
  fixtures load (PL-09 for loaders).
- `test_checks.py`: sources present and sorted on every reason, and banned and claims reasons flag `blocks`.
- `test_properties.py` (hypothesis):
  - tokens are lowercase with no whitespace;
  - a term matches any text made from its tokens;
  - no term matches inside a longer token;
  - length ignores surrounding whitespace;
  - reading points stay within 0 to the weight and never rise as the grade rises;
  - objection points are the floor and never fall as coverage rises.
- `test_cli.py`: `check` exits 0 on the fixtures and 2 on an invalid file.

## Order of work

1. Golden case files from PRD 12.
2. Fixtures.
3. Errors and loader.
4. Text primitives.
5. Checks.
6. CLI `check`.
7. Property tests.
8. Gate, then the pull request.

## Exit criteria

E1-1 to E1-5 of `IMPLEMENTATION_PLAN.md`. Then write `PHASE-2-PLAN.md` and stop.
