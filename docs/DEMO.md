# persona-lab demo script

About 8 minutes. Everything runs on a laptop with no network, no key and no account. Every number below is
from the invented Fernhollow Systems fixtures (product: Tillwise). Say first, and again at the end, that
the personas are invented.

## Before you start

```bash
git clone https://github.com/shanelabountyai/persona-lab && cd persona-lab
uv sync --locked
mkdir -p out          # /out/ is gitignored
```

No credentials exist or are needed. There is no `.env` file and the package reads no environment variable.

## Screen 1: `version` and `check` (1 min)

```bash
uv run persona-lab version
uv run persona-lab check
```

Output of `check` (the first line is the standing statement, printed by every command):

```
Synthetic personas are not real customers. Results are not a substitute for testing with real people. Synthetic data only. No model call. Not deployed.
3 personas, 5 variants, rubric valid.
Judge prompt valid, 5 judge responses, 6 synthetic labels.
```

Exit code 0. **Say:** "Three invented buyers, five invented messages, one rubric file, the judge prompt, the
recorded judge replies and the synthetic labels. Nothing is scored until all of it validates." Then break something on purpose:

```bash
mkdir -p out/bad && cp fixtures/invalid/persona-bad-channel.yaml out/bad/
uv run persona-lab check --personas out/bad
```

```
error: out/bad/persona-bad-channel.yaml: channels.0: Input should be 'email', 'ad' or 'landing'
```

Exit code 2. **Say:** "Every bad input names the file and the key. Twenty-one broken fixtures sit in
`fixtures/invalid/`, each with a test."

## Screen 2: `score` (2 min)

```bash
uv run persona-lab score --out out/results.json
```

```
cafe-owner: 1 E1 (75); 2 E2 (70, tied); 2 E3 (70, tied); 4 E4 (60, blocked); not scored: L1
finance-lead: 1 E1 (70, tied); 1 E3 (70, tied); 3 E2 (65); 4 L1 (40); 5 E4 (60, blocked)
ops-manager: 1 E3 (70); 2 L1 (67); 3 E1 (65, tied); 3 E2 (65, tied); 5 E4 (60, blocked)
Wrote out/results.json.
```

**Say, point at three things:**

1. **Ties stay ties.** E2 and E3 both rank 2 for the café owner, and the next rank is 4 (competition ranking,
   D-008). No hidden key breaks a tie.
2. **E4 is blocked** (a banned term in the rubric) and ranks last for every persona, even where its points
   (60) beat another variant's. Open the file and find its reasons.
3. **L1 is "not scored" for the café owner** because that persona is not on the landing channel (D-006).

Open `out/results.json`: every score lists the reasons that add up to it, and each reason names a
`<file>#<key>` source. Run it twice and compare: `cmp` shows the two files are byte-identical. There is no
timestamp, only input hashes.

## Screen 3: `calibrate` (1.5 min)

```bash
uv run persona-lab calibrate
```

```
Calibration (synthetic labels only; labeller: synthetic (written for the demo; not a real reviewer)).
Synthetic labels only. The labels and the fixture judge responses were written by the same author, so agreement shows only that the two files are consistent with each other. It is not evidence that the judge matches real reviewers.
6 labels; 1 excluded (template judge reply); n = 5.
Exact agreement: 3 of 5 (60%).
Within one: 4 of 5 (80%).
```

**Say:** "This is the part I would not oversell. One person wrote the labels and the judge's replies, so 3 of 5
shows the two files are consistent, nothing more. The value is the mechanism: swap in real reviewers' labels
and the same command gives a real agreement figure." Note the excluded row: a reply that fell back to the
neutral template is counted out, not graded (D-010).

## Screen 4: `report` (2 min)

```bash
uv run persona-lab report --results out/results.json --out out/report.html
open out/report.html
```

**Say:** "One static page. No script, no external request, works from an email attachment." Inspect any number
with the browser's developer tools: it carries a `data-source` naming the reasons it came from. There is no
hover tooltip. The shipped copy is
[`examples/report.html`](../examples/report.html), and a test fails if it drifts from what the code writes.

Refuse a wrong file:

```bash
echo '{}' > out/x.json
uv run persona-lab report --results out/x.json --out out/x.html
```

```
error: out/x.json: statement: missing; this is not persona-lab results JSON
```

Exit code 2, and `out/x.html` is not written.

## What to concede before you are asked

- **The personas are invented people, not real buyers.** A score says how an invented message fits an invented
  persona under a rubric someone wrote. It does not predict opens, clicks or conversions.
- **The "judge" is a fake model.** It replays hand-written replies. No model was called, anywhere.
- **Calibration agreement is self-graded** (same author for labels and replies).
- **Weights and channel limits are illustrative**, not a platform's real limits or a recommendation.
- **Whole-word matching, no stemming** (D-011): "forecast" does not match "forecasting".
- **Not deployed**, and nobody uses it. The report was checked by tests, not opened on a phone.
- Fernhollow Systems and Tillwise are invented and have not been checked against real names (see
  `RELEASE_NOTES.md`).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `uv: command not found` | uv not installed | `brew install uv` |
| `error: ...: Field required` or `Input should be ...` | An input file is invalid | The message names the file and key; fix it, or restore from git |
| `check` or `score` says a persona or variant is not loaded | A judge response or label names an id that does not exist (D-015). `check` validates the same six inputs as `score` (D-023), so the two always agree | Fix the typo in `fixtures/judge/responses.yaml` or `labels.yaml` |
| A rating shows as a template reply | The response's `prompt_sha256` is stale because a persona or `prompt.txt` changed (D-014) | `uv run python scripts/prompt_hashes.py`, then paste the new hashes |
| `report` says "this is not persona-lab results JSON" | `--results` points at a file `score` did not write | Run `score` first |
| `report` exits 2 naming a key, "is not an integer" or "differs from the wording persona-lab writes" | The results JSON was edited by hand or does not match the shape `score` writes (D-022) | Run `score` again rather than editing the JSON |
| `out/` missing | Not created | `mkdir -p out` |

## Run record (E4-2)

Run 2026-12-09 on `phase-4`, macOS, Python 3.12. `version`, `check`, `check` on a broken persona, `score`,
`calibrate` and `report` ran as written above and produced the output shown. The two refusal cases exited 2.
The `score` and `report` output was byte-identical to `examples/results.json` and `examples/report.html`.
`open` and the browser view were not run in this session.

Updated 2026-12-12 (cloud session, branch `fix/five-lens-must-fixes`): `check` now prints a second line for
the judge prompt, judge responses and labels (D-023). Its output above was re-run in that session; the rest
of this record is from 2026-12-09.
