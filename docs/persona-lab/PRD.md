# persona-lab PRD: Synthetic Persona Message Tester

Status: the spec the build follows; Shane answered its open questions on 2026-12-08 (D-002 to D-012). A Lab Intelligence build-log project by Shane LaBounty, written as a
portfolio piece. Decisions in `docs/persona-lab/DECISIONS.md` outrank this document where they differ.

> **Synthetic personas are not real customers.** Every persona, company, product, message and label in this
> project is invented. Results describe how invented messages fare against invented personas under a fixed
> rubric. They are not a substitute for testing with real people.

## 1. What it is

persona-lab is a deterministic Python command-line tool plus a static HTML report. A marketer writes a few
message variants (email subject lines, ad copy, landing-page headlines). persona-lab scores each variant
against each synthetic persona in two ways:

1. **Rubric checks**: pure functions over the text, the persona and a rubric file. Reading level, length
   limit per channel, banned terms, unsubstantiated claim terms, required disclaimer, jargon against the
   persona's vocabulary, and objection coverage.
2. **A judge step** behind a **fake model**: it returns a hand-written fixture response when one is recorded
   for that persona, variant and prompt, and a fixed template response when none is. No API key, no network,
   no real model call, ever.

Every score is an integer, and every point carries its reason and the file and key it came from. A
comparison view ranks the variants for each persona and shows ties as ties. A calibration check compares the
fake judge with a small hand-labelled set and reports agreement, labelled as synthetic labels only.

The invented company is **Fernhollow Systems**. Its invented product, **Tillwise**, is a point-of-sale add-on
that forecasts stock for independent cafés and bakeries.

## 2. Who runs it (roles of the tool)

| Role | Wants | Reads |
|---|---|---|
| **Content marketer** | To know which variant suits which persona, and why, before a real test | Comparison view, per-pair reasons |
| **Marketing-ops reviewer** | A check that gives the same answer every time, runs in CI and can be traced | JSON output, input hashes, sources |
| **Brand/legal reviewer** | No banned terms, no unsubstantiated claims, disclaimers where required | Blocked flags, claim and disclaimer reasons |

## 3. Rules the code keeps

- No randomness, clock, environment variable or network access in `src/`.
- Iteration order is defined everywhere: personas by `id`, variants by `id`, terms in file order, reasons in
  the fixed check order of section 7.
- The same input files give byte-identical JSON and HTML. The order of files in a directory and of entries in
  a list never changes a score or a rank.
- Scores, points, grades, counts and ratings are integers. A percentage is shown only as `k of n` plus
  `floor(100 * k / n)`.
- Word lists, limits and weights are data in `fixtures/rubric.yaml`, never constants in `src/`.

## 4. Input file contracts

All inputs are UTF-8 YAML. Text is NFC-normalised on load. Unknown keys, duplicate ids, missing required
keys and wrong types are errors (exit 2, message names the file and the key, no output written).

### 4.1 Persona (`fixtures/personas/<id>.yaml`, one per file)

```yaml
id: cafe-owner                 # slug [a-z0-9-]+, equals the file stem
name: Owner-operator, single café
role: Owns and runs one café; does the ordering on Sunday nights
goals:                          # 1..10 strings, shown in the report, not scored
  - Stop throwing away unsold bakes
channels: [email, ad]           # non-empty subset of {email, ad, landing}; see Q2
reading_level_max: 7            # integer 0..20, ARI grade (section 6.1)
vocabulary:                     # terms this persona uses and understands; 0..50
  - waste
  - stock
  - suppliers
  - weekend rush
  - margin
objections:                     # 1..10
  - id: price
    text: Worried it costs more than it saves
    keywords: [price, cost, per month, free trial]
  - id: time
    text: No time to set up another tool
    keywords: [minutes, set up, quick]
  - id: trust
    text: Does not want to hand over sales data
    keywords: [your data, own]
```

The other two shipped personas, used by the worked examples:

| id | channels | reading_level_max | vocabulary | objections (keywords) |
|---|---|---|---|---|
| ops-manager | email, landing | 11 | forecast, par levels, sku, integration, multi-site | integration (integration, integrates, pos); rollout (rollout, sites, training) |
| finance-lead | landing, email | 12 | cost of goods, margin, payback, variance | roi (payback, return, cost); lock-in (contract, cancel anytime) |

### 4.2 Variant set (`fixtures/variants/<set>.yaml`)

```yaml
set: spring-email
product: Tillwise
variants:
  - id: E1                       # unique across all loaded sets
    channel: email               # one of email, ad, landing
    text: "Your weekend rush, forecast"
    disclaimer: null             # optional footer text, read only by the disclaimer check
    substantiation: {}           # claim term -> evidence reference (invented, labelled)
```

### 4.3 Rubric (`fixtures/rubric.yaml`)

```yaml
limits:                          # illustrative, not any platform's real limit
  email: 60
  ad: 125
  landing: 70
banned_terms: [guaranteed, risk-free, miracle]
claim_terms: [fastest, proven, number one, cut waste]
disclaimers:
  - id: trial
    triggers: [free trial]
    text: "No card needed. Cancel anytime."
jargon: [ai-powered, synergy, par levels, sku, omnichannel]
weights:                         # illustrative; max total 100
  reading: 15
  reading_step: 5
  length: 10
  banned: 10
  claims: 10
  disclaimer: 5
  jargon_clear: 5
  vocabulary: 5
  objections: 15
  judge_per_point: 5             # rating 0..5, so judge max is 25
```

### 4.4 Judge fixtures (`fixtures/judge/responses.yaml`) and prompt (`fixtures/judge/prompt.txt`)

```yaml
model: fake-judge-v1
source: Hand-written fixture responses (synthetic)
responses:
  - persona: cafe-owner
    variant: E1
    prompt_sha256: "<sha256 of the rendered prompt>"
    rating: 4                    # integer 0..5
    rationale: Names the weekend rush she plans around.
```

### 4.5 Calibration labels (`fixtures/calibration/labels.yaml`)

```yaml
labeller: synthetic (written for the demo; not a real reviewer)
labels:
  - persona: cafe-owner
    variant: E1
    rating: 4                    # integer 0..5
```

## 5. Text primitives

- **Tokens.** Replace `’` with `'`, lowercase with `str.lower()`, then take every match of
  `[^\W_]+(?:'[^\W_]+)*`. Punctuation and hyphens split tokens: `risk-free` gives `risk`, `free`.
- **Term match.** A term (from any list) is tokenised the same way. It matches when its tokens appear as a
  contiguous run in the text's tokens. Whole tokens only, no stemming, no substring: `guarantee` does not
  match `guaranteed`, `stock` does not match `stocktake`.
- **Length** is the number of Unicode code points in the text after stripping leading and trailing
  whitespace.
- **Sentences** `s` is the number of matches of `[.!?]+(?=\s|$)`, or 1 when there are none.
- **Letters** `c` is the sum of the token lengths, not counting apostrophes. **Words** `w` is the token count.

## 6. Rubric checks (pure functions)

Each check returns one or more reasons. A reason is `(check, points, max_points, detail, sources)`. Sources
are `<file>#<key>` strings, sorted.

### 6.1 Reading level (`reading`, persona-dependent)

Automated Readability Index in integer arithmetic:
`N = 471*c*s + 50*w*w - 2143*w*s`, `grade = max(0, ceil(N / (100*w*s)))`, computed as
`max(0, -((-N) // (100*w*s)))`. Text with no tokens is an input error.
Points: `reading` if `grade <= reading_level_max`, else `max(0, reading - reading_step * (grade - max))`.

### 6.2 Length (`length`)

Points `length` if length `<= limits[channel]`, else 0.

### 6.3 Banned terms (`banned`)

Every banned term that matches is listed. Points `banned` if none match, else 0. Any match **blocks** the
variant (section 8).

### 6.4 Unsubstantiated claims (`claims`)

A claim term that matches and has no non-empty entry in `substantiation` is unsubstantiated. Points `claims`
if none are, else 0. Any unsubstantiated claim **blocks** the variant. Substantiation keys for terms that do
not appear are ignored.

### 6.5 Required disclaimer (`disclaimer`)

A disclaimer is required when any of its triggers matches the text. It is present when the tokens of its
`text` appear as a contiguous run in the tokens of the variant's `disclaimer`. Points `disclaimer` when every
required disclaimer is present or none is required, else 0.

### 6.6 Jargon and vocabulary (`jargon_clear`, `vocabulary`, persona-dependent)

Unfamiliar jargon: distinct rubric jargon terms that match the text and whose token sequence is not one of
the persona's vocabulary terms. Points `jargon_clear` if there are none, else 0.
Vocabulary hits: distinct persona vocabulary terms that match the text. Points `vocabulary` if there is at
least one, else 0.

### 6.7 Objection coverage (`objections`, persona-dependent)

An objection is covered when any of its keywords matches the text. Points
`objections * covered // total` (floor).

Only the disclaimer check reads the `disclaimer` field. Every other check reads `text` only.

## 7. The judge step and its fallback

A `Judge` protocol takes `(persona, variant)` and returns `JudgeReply(rating, rationale, origin, source)`.
The one implementation, `FakeJudge`, never makes a call:

1. Render `fixtures/judge/prompt.txt` with the persona's canonical YAML and the variant's text, and hash it
   with SHA-256.
2. If `responses.yaml` has an entry for `(persona, variant)` with that `prompt_sha256`, reply with its
   rating and rationale: origin `fixture`, source `fixtures/judge/responses.yaml#<persona>/<variant>`.
3. Otherwise reply with the **template fallback**: rating 3, origin `template`, source `template:neutral`,
   and a rationale saying why. It is either "No recorded judge response for persona `<p>` and variant
   `<v>`; neutral rating 3 of 5 applied." or, when an entry exists with a different hash, "Recorded judge
   response is stale (prompt changed); neutral rating 3 of 5 applied."

Judge points are `judge_per_point * rating`. The report says on every judge cell whether it came from a
fixture or the template.

## 8. Scoring and ranking

- **Pairs.** A variant is scored against a persona only when its channel is in the persona's `channels`.
  Other pairs are listed as "not scored for this persona".
- **Total** is the sum of the points of the pair's reasons, in this order: reading, length, banned, claims,
  disclaimer, jargon_clear, vocabulary, objections, judge. Maximum 100 with the illustrative weights.
- **Blocked.** A variant with a banned term or an unsubstantiated claim is blocked for every persona.
- **Rank** for each persona: sort by blocked (unblocked first), then total (high first). Equal
  `(blocked, total)` share a rank under competition ranking (1, 2, 2, 4) and are marked **tied**. Within a tie
  the display order is variant id ascending, and the report says the order is alphabetical, not a preference.
  No other key ever breaks a tie.

## 9. Calibration

For each label, run the judge for that pair. Pairs whose reply came from the template are **excluded** and
counted. For the rest, report `n`, exact agreement (`judge == label`) and within-one agreement
(`|judge - label| <= 1`), each as `k of n` and `floor(100*k/n)`%. With `n = 0` the report says "no comparable
pairs" and shows no percentage.

Everywhere it appears, calibration is labelled: **synthetic labels only**. The labels and the fixture
responses were written by the same author, so agreement shows only that the two files are consistent with
each other. It is not evidence that the judge matches real reviewers.

## 10. Outputs

- `persona-lab check`: validate all inputs, print counts, exit 0 or 2.
- `persona-lab score --out results.json`: canonical JSON (sorted keys, `ensure_ascii=False`, two-space indent,
  trailing newline). It includes the SHA-256 of every input file, every pair's reasons and the rankings. It
  has no timestamp.
- `persona-lab calibrate`: the calibration summary, in the terminal and in the JSON.
- `persona-lab report --results results.json --out out/report.html`: one static HTML file, with no script and
  no external request. It contains:
  1. A banner with the synthetic-personas statement from the top of this document.
  2. Inputs: each file with its hash.
  3. For each persona: a comparison table (rank, tied marker, blocked marker, total, one column per check,
     judge origin).
  4. For each pair: every reason with its points, detail and sources.
  5. Calibration, labelled synthetic labels only.
  6. How to read this page, and what it does not show.

  Every number on the page is rendered through scorebook's `num(value, source)` pattern, so it carries a
  `data-source` naming where it came from.

Every command's terminal output starts with the synthetic-personas statement.

## 11. Phases

0 scaffold; 1 pure checks and golden fixtures (sections 5 and 6, examples E-01 to E-23); 2 judge, scoring,
ranking and calibration (E-24 to E-35); 3 static HTML report; 4 demo and closeout. Exit criteria are in
`IMPLEMENTATION_PLAN.md`.

## 12. Worked examples (golden fixtures, derived by hand)

Each line is a test. Persona and rubric values are those in section 4. `w` is the weight table.

### Text primitives
| # | Input | Expected |
|---|---|---|
| E-01 | tokens of `Cut waste, not corners.` | `cut, waste, not, corners` |
| E-02 | tokens of `Tillwise’s risk-free trial` | `tillwise's, risk, free, trial` (curly apostrophe normalised) |
| E-03 | does `stock` match `Stocktake in minutes`? | no: whole tokens only |

### Length (email limit 60)
| # | Text | Expected |
|---|---|---|
| E-04 | `Your weekend rush, forecast` | length 27, pass, 10 points |
| E-05 | `x` repeated 60, then 61 | 60 passes (10); 61 fails (0) |
| E-06 | `"  Hello  "` | length 5 after stripping |

### Banned and claims
| # | Text, substantiation | Expected |
|---|---|---|
| E-07 | `A risk-free start for your café` | banned `risk-free`; 0 points; blocked |
| E-08 | `We guarantee fresh counts` | no banned match (`guarantee` is not `guaranteed`); 10 points |
| E-09 | `The fastest stock count in town`, `{}` | `fastest` unsubstantiated; 0; blocked |
| E-10 | same, `{fastest: "evidence note (invented)"}` | substantiated; 10 points; not blocked |
| E-11 | `Cut waste, not corners.`, `{}` | multi-word claim `cut waste` unsubstantiated; 0; blocked |

### Disclaimer
| # | Text, disclaimer | Expected |
|---|---|---|
| E-12 | `Start a free trial today`, null | `trial` required and missing; 0 points |
| E-13 | same, `No card needed. Cancel anytime.` | present; 5 points |
| E-14 | `Count less. Bake more.`, null | not required; 5 points |

### Reading level (ARI)
| # | Text | c, w, s | N | Expected grade |
|---|---|---|---|---|
| E-15 | `Your weekend rush, forecast` | 23, 4, 1 | 10833 + 800 − 8572 = 3061 | ceil(3061/400) = **8** |
| E-16 | `Count less. Bake more.` | 17, 4, 2 | 16014 + 800 − 17144 = −330 | ceil(−0.41) = 0 → **0** |
| E-17 | `Multi-site forecasting integrates with your existing point-of-sale configuration` | 70, 11, 1 | 32970 + 6050 − 23573 = 15447 | ceil(14.04) = **15** |
| E-18 | points: E-15 for cafe-owner (max 7); E-17 for finance-lead (max 12); E-16 for cafe-owner | | | 15 − 5×1 = **10**; 15 − 5×3 = **0**; **15** |

### Jargon, vocabulary, objections
| # | Persona, text | Expected |
|---|---|---|
| E-19 | cafe-owner, `Set par levels for every SKU` | unfamiliar jargon `par levels`, `sku`: jargon_clear 0; vocabulary hits 0: 0 |
| E-20 | ops-manager, same text | jargon in vocabulary: jargon_clear 5; hits `par levels`, `sku`: vocabulary 5 |
| E-21 | cafe-owner, `AI-powered synergy for your stock` | unfamiliar `ai-powered`, `synergy`: 0; hit `stock`: 5 |
| E-22 | cafe-owner, `Set up in minutes. Your data stays yours.` | time and trust covered, 2 of 3: 15×2//3 = **10** |
| E-23 | ops-manager (objections integration, rollout), `Integrates with your POS` | 1 of 2: 15×1//2 = **7** (floor) |

### Judge
| # | Situation | Expected |
|---|---|---|
| E-24 | fixture for (cafe-owner, E1), hash matches, rating 4 | 20 points, origin fixture |
| E-25 | no fixture for (cafe-owner, E2) | rating 3, 15 points, origin template, "No recorded judge response…" |
| E-26 | fixture exists, hash differs | rating 3, origin template, "…is stale (prompt changed)…" |
| E-27 | fixture rating 6 | input error, exit 2, names the file and key |

### Full scores for cafe-owner (email variants; judge: E1 fixture 4, E3 fixture 3, E2 and E4 template)
| # | Variant | reading, length, banned, claims, disclaimer, jargon, vocab, objections, judge | Total |
|---|---|---|---|
| E-28 | E1 `Your weekend rush, forecast` | 10, 10, 10, 10, 5, 5, 5 (`weekend rush`), 0, 20 | **75** |
| E-29 | E2 `Start a free trial today` (no disclaimer) | 15 (grade 0), 10, 10, 10, 0, 5, 0, 5 (1 of 3), 15 | **70** |
| E-30 | E3 `Count less. Bake more.` | 15, 10, 10, 10, 5, 5, 0, 0, 15 | **70** |
| E-31 | E4 `A risk-free start for your café` | 15 (N=−776, grade 0), 10, 0, 10, 5, 5, 0, 0, 15 | **60**, blocked |

### Ranking, applicability, calibration, determinism
| # | Situation | Expected |
|---|---|---|
| E-32 | ranking for cafe-owner over E1 to E4 | 1 E1 (75); 2 E2 (70) tied; 2 E3 (70) tied; 4 E4 (60) blocked |
| E-33 | landing variant against cafe-owner (`[email, ad]`) | not scored; listed under "not scored for this persona" |
| E-34 | calibration over six labels: judge/label (4,4) (3,3) (2,4) (5,4) (1,1), plus one template pair | 1 excluded; n 5; exact 3 of 5 (60%); within one 4 of 5 (80%) |
| E-35 | calibration where every pair is template | n 0; "no comparable pairs"; no percentage; no division error |
| E-36 | same inputs, persona files and list entries shuffled | byte-identical JSON and HTML |

## 13. Acceptance criteria

- **PL-01** Every example in section 12 is a passing test.
- **PL-02** Each pair's total equals the sum of its reasons' points, and every reason has at least one source.
- **PL-03** Byte-identical outputs for the same inputs, whatever the input order (property test).
- **PL-04** No `random`, `time`, `datetime.now`, `os.environ`, `socket`, `urllib`, `http` or `requests`
  in `src/`. A test with sockets disabled runs every command.
- **PL-05** No float anywhere in the results JSON (a test walks it).
- **PL-06** Ties are shown as ties and never broken by a hidden key.
- **PL-07** The synthetic-personas statement appears in terminal output, JSON, HTML and the README.
- **PL-08** Calibration is labelled "synthetic labels only" wherever it appears.
- **PL-09** Invalid input exits 2, names the file and key, and writes nothing.
- **PL-10** The gate passes: `uv sync --locked`, `ruff check`, `ruff format --check`, `mypy`, `pytest`.
- **PL-11** A wording test scans docs, fixtures and the generated report for forbidden claims. It looks for
  live, launched, in production, users, PMI and "26 to 3", and allows "customers" only in the
  synthetic-personas statement. The lines that state these rules (in `CLAUDE.md`, and PL-11 itself) are on a
  short allowlist, matched by exact line text, so they cannot hide a new occurrence.

## 14. Non-goals

A real model call or API key; real personas, audience data or exports; predicted lift, conversion or any
statistic about real behaviour; statistical significance or kappa (the label set is too small for either to
mean anything); stemming, synonyms or other NLP; languages other than English; generating variants; a server,
hosting or deployment.

## 15. Not verified

- Whether ARI means much on headline-length text. It was designed for passages; E-16 shows a short line
  bottoming out at grade 0.
- Whether "Fernhollow Systems" or "Tillwise" is a real company or product name. To be checked before the
  repo is promoted.
- The channel limits are illustrative and are not checked against any ad platform's or mail client's real
  limits.
- Calibration agreement is circular by construction (section 9).
- Unicode handling beyond NFC and the curly apostrophe.

## 16. Decisions for Shane

Each has a recommended default (first). **All eleven were answered by Shane on 2026-12-08 with the
recommended default.** They are recorded as D-002 to D-012 in `DECISIONS.md`.

- **Q1 Reading-level formula.** (a) ARI in integer arithmetic, recommended; (b) Flesch-Kincaid with a
  syllable heuristic; (c) a word-length cap only.
- **Q2 Persona channel.** (a) `channels` list, and pairs off-channel are not scored, recommended; (b) one
  channel per persona; (c) score every variant against every persona.
- **Q3 Blocked variants.** (a) rank below all unblocked, flagged, recommended; (b) points only; (c) leave
  them out of the ranking.
- **Q4 Tie ranking.** (a) competition 1, 2, 2, 4, recommended; (b) dense 1, 2, 2, 3.
- **Q5 Judge fallback.** (a) neutral rating 3 labelled template, recommended; (b) no judge points, scored out
  of 75; (c) a rating derived from the rubric.
- **Q6 Calibration and the template.** (a) exclude template pairs and count them, recommended; (b) include
  them.
- **Q7 Term matching.** (a) whole-token runs, no stemming, recommended; (b) substring; (c) light stemming.
- **Q8 Invented names.** (a) Fernhollow Systems / Tillwise, recommended; (b) other names.
- **Q9 Dependency pins.** (a) keep the sibling pins exactly, recommended; (b) bump to the current patch
  releases.
- **Q10 CI actions.** (a) keep `checkout@v4` and `setup-uv@v6` as the siblings do, recommended; (b) bump to
  v7 and v10; (c) SHA-pin.
- **Q11 Bootstrapping `main`.** (a) Claude pushes one empty root commit to `main`, once, so the kickoff PR
  has a base, recommended; (b) Shane does it; (c) open the first PR against another base.
