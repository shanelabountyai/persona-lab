# persona-lab decisions

Decisions in force. A row here outranks the PRD. Rows are never edited, renumbered or deleted; a reversed
decision gets a new row that names the old one.

| # | Problem | Options | Decision | How to change it | Who |
|---|---|---|---|---|---|
| D-001 | Merge policy. The sibling repos merge if green (scorebook D-018, yardstick D-93) | (a) draft PRs only, never merge; (b) merge if green | **(a)**, from Shane's kickoff brief, 2026-12-08: draft PRs only, stacked (kickoff → main, phase-1 → kickoff); never push `main`, never force-push, never merge | A new row from Shane | Shane |
| D-002 | Dependency pins (PRD Q9). The sibling pins are a patch behind PyPI as of 2026-12-08 | (a) keep the sibling pins; (b) bump to the current patch releases | **(a)**: the same pins as scorebook and yardstick (pydantic 2.14.3, typer 0.29.1, pyyaml 6.0.3, pytest 9.2.0, hypothesis 6.170.15, ruff 0.17.5, mypy 2.4.1, types-PyYAML 6.0.12.20261113, hatchling 1.33.0) | A new row naming each bump | Shane, 2026-12-08 |
| D-003 | CI action versions (PRD Q10) | (a) `actions/checkout@v4`, `astral-sh/setup-uv@v6` as the siblings use; (b) v7 / v10; (c) SHA-pin | **(a)** | A new row; test the bump on a branch first | Shane, 2026-12-08 |
| D-004 | The repo was empty, so `main` did not exist as a base for the kickoff PR (PRD Q11) | (a) Claude pushes one empty root commit to `main`, once; (b) Shane does it; (c) another base | **(a)**: a one-time exception to "never push main". One empty commit only; every other change reaches `main` by a draft PR | Not reversible once pushed; later rows cannot widen it | Shane, 2026-12-08 |
| D-005 | Reading-level formula (PRD Q1) | (a) ARI in integer arithmetic; (b) Flesch-Kincaid; (c) word-length cap | **(a)**, PRD 6.1 | A new row and new worked examples | Shane, 2026-12-08 |
| D-006 | Persona channel (PRD Q2) | (a) a `channels` list, off-channel pairs not scored; (b) one channel; (c) score all pairs | **(a)**, PRD 8 | A new row | Shane, 2026-12-08 |
| D-007 | Blocked variants (PRD Q3) | (a) rank below every unblocked variant, flagged; (b) points only; (c) not ranked | **(a)**, PRD 8 | A new row | Shane, 2026-12-08 |
| D-008 | Tie ranking (PRD Q4) | (a) competition 1, 2, 2, 4; (b) dense 1, 2, 2, 3 | **(a)**, PRD 8 | A new row | Shane, 2026-12-08 |
| D-009 | Judge fallback (PRD Q5) | (a) neutral rating 3, labelled template; (b) no judge points; (c) derived from the rubric | **(a)**, PRD 7 | A new row | Shane, 2026-12-08 |
| D-010 | Calibration and template replies (PRD Q6) | (a) exclude and count them; (b) include them | **(a)**, PRD 9 | A new row | Shane, 2026-12-08 |
| D-011 | Term matching (PRD Q7) | (a) whole-token runs, no stemming; (b) substring; (c) light stemming | **(a)**, PRD 5 | A new row and new worked examples | Shane, 2026-12-08 |
| D-012 | Invented names (PRD Q8) | (a) Fernhollow Systems / Tillwise; (b) other names | **(a)**. Not yet checked against real company or product names (PRD 15) | A new row; rename across fixtures and docs | Shane, 2026-12-08 |
