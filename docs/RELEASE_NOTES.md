# persona-lab release notes

Synthetic personas are not real customers. Synthetic data only. No model call. Not deployed.

## 0.1.0 (Phase 4, 2026-12-09)

Four commands (`check`, `score`, `calibrate`, `report`), a rubric held as data, a fake judge that replays
fixture responses, and a static HTML report. See [`DEMO.md`](DEMO.md) for the walk-through and
[`persona-lab/DECISIONS.md`](persona-lab/DECISIONS.md) (D-001 to D-019) for every call made.

## Closure deliverables

| Deliverable | Status | Link |
|---|---|---|
| Demo script | Done | [`docs/DEMO.md`](DEMO.md) |
| Exec brief, "persona-lab in Brief" | Published 2026-12-11; screenshots re-taken from the restyled report and republished 2026-12-14 (Phase 5 step 4). Private until Shane shares it | https://claude.ai/artifact/VoF2TELLrQ45HLo4iRWgG1 |
| Design brief, "persona-lab Design Brief" (Phase 5, D-021) | Drafted 2026-12-12; defaults taken (D-022) | https://claude.ai/artifact/AsSwv83ffHxnV2h2sPjFaD |
| Mockups, "persona-lab Screens" (Phase 5, D-022) | Done 2026-12-14 | https://claude.ai/artifact/AaHe4Jxixm6JrarWZUZckY |
| LinkedIn drafts in the Lab Intelligence Ledger | **Not drafted.** Waiting for Shane's go (D-018) | Ledger: https://claude.ai/artifact/Ai5xKScgT2sWtqXRQ1ZA8i |
| Cost review | Done (D-019) | below |

## Cost review

Baseline: nothing runs and nothing bills.

| Item | Finding | Decision |
|---|---|---|
| Crons and schedulers | None. `.github/workflows/ci.yml` triggers on push and pull request only | Keep (none) |
| Uptime or health pings | None | Keep (none) |
| Databases | None | Keep (none) |
| Vercel or any host | None; not deployed | Keep (none) |
| LLM calls and keys | None; the judge is a fake model, no key exists | Keep (none) |
| Storage and paid resources | None | Keep (none) |

Restore notes: none, because nothing was slowed or turned off.

## Not verified

- **Invented names (PRD 15, E4-4).** Fernhollow Systems and Tillwise were not checked against real company or
  product names; that needs a web search that was not run. Hand step for Shane.
- The report page was not opened on a phone. In a 1400px headless-Chrome render (taken for the brief's screenshots), the ranking table runs about 60px past the page's 68rem column; it is readable, not fixed.
