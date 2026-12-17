# persona-lab Phase 2 plan: judge, scoring, ranking and calibration

Branch `phase-2`, cut from `phase-1`. Draft pull request → `phase-1`. Never merged by Claude (D-001). Nothing
is deployed and all data is synthetic. Starts only after Shane's OK.

## Goal

Whole scores, rankings and calibration as canonical JSON, built on the Phase 1 checks (PRD 7 to 10).

## Modules (`src/persona_lab/`)

| Module | Contents |
|---|---|
| `judge.py` | `Judge` protocol, `JudgeReply(rating, rationale, origin, source)`, `FakeJudge`. It renders `fixtures/judge/prompt.txt` with the persona's canonical YAML and the variant text, then hashes it with SHA-256 (`hashlib`, standard library). A fixture reply is used when the hash matches; otherwise the template fallback gives a neutral rating 3, with "missing" or "stale" wording (D-009). It makes no call |
| `models.py` | Adds `JudgeFile` and `LabelFile` (PRD 4.4, 4.5), with ratings 0 to 5 |
| `scoring.py` | Pairs (channel in the persona's `channels`, D-006); the reasons in `CHECKS` order plus the judge reason; total = sum of points (PL-02); blocked; competition ranking with tied markers (D-007, D-008) |
| `calibration.py` | Template pairs excluded and counted (D-010); `n`, exact and within-one agreement as `k of n` and `floor(100*k/n)`; `n = 0` gives "no comparable pairs" |
| `canonical.py` | JSON with sorted keys, `ensure_ascii=False`, two-space indent and a trailing newline. It includes input file hashes and the synthetic-personas statement, and no timestamp |
| `cli.py` | `score --out results.json` and `calibrate` |

## Fixtures

- `fixtures/judge/prompt.txt` and `responses.yaml`: entries for (cafe-owner, E1) rating 4 and
  (cafe-owner, E3) rating 3, plus others written for the demo. Each `prompt_sha256` is computed by a small
  script outside `src/` and checked in.
- `fixtures/calibration/labels.yaml`: labeller "synthetic (written for the demo; not a real reviewer)".
- Golden cases for E-24 to E-36 in the Phase 1 format, extended with `check: judge | score | rank |
  calibrate | determinism`.

## Tests

- `test_golden.py` covers E-24 to E-36.
- PL-02: the total equals the sum of the reasons, over every fixture pair.
- PL-03: a property test that shuffles persona files, variant files and list entries and expects
  byte-identical JSON.
- PL-04: every command runs with `socket.socket` patched to raise.
- PL-05: a walk over the results JSON finds no float.
- PL-06: tied variants share a rank, and no hidden key breaks a tie.
- PL-08: the calibration output carries "synthetic labels only".
- The scaffold's forbidden-import list stays as it is. `hashlib` is allowed; the list is not loosened.

## Open questions to settle at the start of Phase 2

None known. The judge prompt's wording is a fixture, not code; changing it later makes every fixture stale,
which the fallback reports.

## Exit criteria

E2-1 to E2-4 of `IMPLEMENTATION_PLAN.md`. Then write `PHASE-3-PLAN.md` and stop.
