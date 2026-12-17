# fixtures

Every file here is synthetic. Fernhollow Systems, Tillwise, the personas, the messages, the evidence notes,
the judge responses and the calibration labels are all invented. **Synthetic personas are not real
customers.**

Phase 0 ships this file only. Each later phase adds its own directory, and its file contract is in
`docs/persona-lab/PRD.md` section 4.

| Path | Contents | Contract | Phase |
|---|---|---|---|
| `personas/<id>.yaml` | One persona per file: role, goals, channels, reading level, vocabulary, objections | PRD 4.1 | 1 |
| `variants/<set>.yaml` | A set of message variants, each with a channel, text, optional disclaimer and substantiation | PRD 4.2 | 1 |
| `rubric.yaml` | Channel limits, banned and claim terms, disclaimers, jargon, weights (all illustrative) | PRD 4.3 | 1 |
| `invalid/` | One broken input per loader error, each named for the error it must raise | PRD 4, PL-09 | 1 |
| `cases/` | Golden cases: one YAML file per worked example (E-01 onward), with the inputs and the expected values derived by hand in PRD 12 | PRD 12 | 1 |
| `judge/prompt.txt`, `judge/responses.yaml` | The fake judge's prompt template and hand-written fixture responses. After changing the prompt or a persona, run `uv run python scripts/prompt_hashes.py` and copy the new hashes in by hand (D-014) | PRD 4.4, 7 | 2 |
| `calibration/labels.yaml` | Synthetic labels for the calibration check | PRD 4.5, 9 | 2 |

## Rules

- An expected value in `cases/` comes from PRD section 12 and is never edited to make a test pass. If the PRD
  is wrong, fix the PRD and add a `DECISIONS.md` row in the same pull request.
- No real company, person, product or export. Addresses, if any, are under `example.com`.
- The golden case format is defined in `docs/persona-lab/PHASE-1-PLAN.md`. Phase 2 adds the checks `judge`,
  `judge_file`, `score`, `rank`, `calibrate` and `determinism`. A `judge` case may carry its own
  `responses` list and a `calibrate` case its own `labels` list; otherwise the shipped files are used.
- The shipped labels reproduce E-34: five recorded pairs and one template pair.
