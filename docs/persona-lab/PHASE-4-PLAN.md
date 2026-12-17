# persona-lab Phase 4 plan: demo and closeout

Branch `phase-4`, cut from `phase-3`. Draft pull request → `phase-3`. Never merged by Claude (D-001). Nothing
is deployed and all data is synthetic. Starts only after Shane's OK.

## Goal

The project is legible to someone who is not Shane (`IMPLEMENTATION_PLAN.md`, Phase 4).

## Deliverables

| Item | Notes |
|---|---|
| `docs/DEMO.md` | Screen by screen: `check`, `score`, `calibrate`, `report`, with the exact commands, what to say at each stop, a troubleshooting table and a "what to concede before you're asked" section. **Every command is run once and its output recorded (E4-2).** Check that any file or key it names exists |
| Exec brief | "persona-lab in Brief" via the `exec-brief` skill, for a non-engineering reader, with scope honesty near the top (synthetic, no model call, not deployed). Needs Shane's go: it publishes an artifact |
| LinkedIn drafts | Into the Lab Intelligence Ledger, tagged to the project and a pillar, no two adjacent drafts sharing a pillar. Mine the defects found and the hardest bug first. Needs Shane's go: it edits an artifact |
| Cost review | Expected all "none": no cron, no database, no model key, no deploy, no auto-deploy. Record the baseline as "nothing runs" |
| `docs/RELEASE_NOTES.md` | Every artifact URL, so none is lost |
| README pass | Replace the build status with the finished one; keep the statement and the At a glance block |
| Invented-name check (E4-4) | Fernhollow Systems and Tillwise against real names (PRD 15, D-012). Needs web search; if not done, list it as not verified |

## Open questions to settle at the start of Phase 4

- Whether to publish the exec brief and edit the Ledger in this session or leave them as Shane's hand steps.

## Exit criteria

E4-1 to E4-5 of `IMPLEMENTATION_PLAN.md`. Then stop.
