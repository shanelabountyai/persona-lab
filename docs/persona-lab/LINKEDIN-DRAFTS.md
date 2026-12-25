# persona-lab: LinkedIn drafts (prep for closure item E4-3)

Drafts for Shane to edit, written 2026-12-20 by an unattended run (D-034). E4-3 is still Shane's decision (Decisions-for-Shane item 8, `docs/reviews/five-lens-2026-12-11.md`): go on these drafts into the Lab Intelligence Ledger, or drop them from E4-3 with a D-row. **Nothing here was posted or added to the Ledger.** Byline: Shane LaBounty (title and byline are Shane's to set).

The personas are invented people, not real buyers (the standing statement in `README.md` says it in full). Every figure below comes from the invented Fernhollow Systems fixtures and was printed by a command in this repository, named beside it. No career facts about Shane, no client or client result, no employer named, no years-of-experience line, none of the banned phrases.

**Name note.** The drafts do not name the invented product. The D-012 check (D-035) found a real Shopify app called Tillwise, listed with a date of 2026-09-16, in a nearby space (cash reconciliation at the till). Until Shane decides on a rename, the drafts name only the tool (persona-lab) and call the company and messages "made up".

## Sources read

`README.md` (scope and At a glance), `docs/DEMO.md` (screens 1 to 4, "What to concede"), `docs/RELEASE_NOTES.md`, `docs/reviews/five-lens-2026-12-11.md` (verdict, items 1 and 6, "What held up"), `docs/persona-lab/DECISIONS.md`, `NEXT.md`, `examples/results.json`. The Phase 4 plan says to mine "the defects found and the hardest bug first"; angle D is that one.

## Dedupe against the Ledger

The Ledger was read only on 2026-12-20: 205 posts, none from persona-lab. Close themes already queued (post numbers and quoted figures below are as read from the Ledger on 2026-12-20; they are not checked in this repo):

- ledgerleave #135 ("Both of my engines agreed on all 5,057 ledger entries. That told me almost nothing.") and footnote #140 ("My AI grader said 49 of 51 answers were supported. I won't quote that number anywhere."): the self-graded-agreement lesson. This drops angle C.
- onbrand #200 ("Most of a brand guide is arithmetic. We still enforce it by eye.") is near angle A's "rules as checks" territory. A is framed on ranking, not enforcement. Read them side by side before queueing both.
- bracketry #115 covers ties, so ties stay out of these drafts.

## Harvested angles

| # | Working hook | Pillar | Anchor (command and output) | Source passage | Why it is new | Guardrail risk |
|---|---|---|---|---|---|---|
| A | The highest-scoring message came last, on purpose | MarTech (content ops) | `uv run persona-lab score --out out/results.json` → `finance-lead: … 4 L1 (40); 5 E4 (60, blocked)`; E4's reason in `examples/results.json`: `Banned term(s) 'risk-free'; the variant is blocked.` | DEMO.md screen 2: "E4 is blocked (a banned term in the rubric) and ranks last for every persona, even where its points (60) beat another variant's"; D-007 | No Ledger post on message compliance gates | Synthetic scores; must not read as a prediction of opens or clicks. **Drafted.** |
| B | My synthetic-persona tool says its personas are not real people before it says anything else | AI | `uv run persona-lab check` → its first line is the standing statement from `README.md` (every command prints it; not repeated here, see the note under draft B) | README "Scope and honesty"; DEMO.md "What to concede before you are asked"; CLAUDE.md honesty rule (say it "wherever results appear") | No synthetic-persona post in the Ledger | Must not claim how others use synthetic personas (no source). **Drafted.** |
| C | The judge agreed with my labels 3 of 5 times, and that proves nothing, because I wrote both | AI | `uv run persona-lab calibrate` → `Exact agreement: 3 of 5 (60%).` | DEMO.md screen 3: "One person wrote the labels and the judge's replies, so 3 of 5 shows the two files are consistent, nothing more" | **Duplicate** of #135 and #140 | **Unused.** |
| D | An outside review found my own brief overclaiming, under a footer that said every figure came from the tests | Impact | Review item 1: three claims in the published brief, verified against the repo (not a command output) | `docs/reviews/five-lens-2026-12-11.md` item 1; D-025 | New for this project; near storage #27 and rental #98 (reviews finding things) | The brief is still private, and item 6's wording is still with Shane (D-030); posting about it before it is shared reads oddly. **Unused.** |

Recommendation: A first (concrete, legible to a CMO, no overlap), then B.

## Draft A (MarTech)

> The highest-scoring message in my test came last. On purpose.
>
> I built a small tool, persona-lab, that scores marketing messages against invented buyer personas: reading level, length for the channel, jargon, claims, and a rating from a stand-in "judge". It's a sample build. The company, the buyers and the messages are all made up.
>
> One of the email subject lines was "A risk-free start for your café". Against the invented finance lead, it scored 60. Another message scored 40. The tool still ranked the 60 last.
>
> "Risk-free" sits on the rubric's banned list, so the message is blocked. A blocked message drops below every message that isn't blocked, whatever its points say. The report shows the points anyway, with the reason beside them, so nobody wonders where the 60 went.
>
> I built it that way because a compliance problem isn't a few points off. A message that can't go out shouldn't be able to win on readability.
>
> How does your team handle it when the highest-scoring copy is the copy legal won't sign off?
>
> #marketingops #contentoperations #martech #brandcompliance

Figures used: "60", "40" and "ranked … last" are from `uv run persona-lab score --out out/results.json` (`finance-lead: 1 E1 (70, tied); 1 E3 (70, tied); 3 E2 (65); 4 L1 (40); 5 E4 (60, blocked)`), run 2026-12-20; the subject line and the banned term are from `fixtures/variants/spring-email.yaml` (E4) and `fixtures/rubric.yaml` (`banned_terms`). Synthetic personas and messages.

## Draft B (AI)

> I built a synthetic-persona tool. The first thing it prints is that its personas aren't real people.
>
> Every command, before any score, says so, and says the results are no substitute for testing with real people. [Paste the exact first line of `persona-lab check` here.]
>
> That line is a design decision, not a disclaimer at the bottom of a slide. The tool, persona-lab, scores marketing messages against invented buyers using a written rubric and a stand-in judge that replays answers written in advance, or a fixed template answer when none was written. It's useful for one thing: checking copy against rules you've agreed, the same way every time, with a reason behind every point.
>
> It can't tell you what real people will do. So it doesn't get to imply it. The statement is in the terminal output, the data file and the report, and a test scans the project's own docs for a short list of overclaiming words and fails the build if one appears on any line not pinned to a short allowlist.
>
> The fastest way to lose trust in an AI tool is to let its output sound more certain than its inputs are. Invented personas in, invented confidence out.
>
> If you're using synthetic personas anywhere in your process, what are you letting them decide?
>
> #ai #marketingops #syntheticdata #martech

Figures used: none. The bracketed line is for the exact first line printed by `uv run persona-lab check` (checked 2026-12-20). It is left out of this file because the PL-11 wording test scans `docs/` and allows that statement only where it is listed (D-017, D-028); quoting it here would fail the build. The "a test fails" sentence is PL-11 (`tests/test_report.py`, allowlist `tests/pl11_allowlist.txt`, D-017 and D-028). Read that test before posting to confirm the wording matches what it scans.

## Unused angles

- **C. Self-graded agreement** (AI): `calibrate` prints `Exact agreement: 3 of 5 (60%)`, and the tool says itself that this proves only that two files written by one person agree. Dropped as a duplicate of Ledger #135 and #140.
- **D. The review that caught my own brief** (Impact): three claims corrected in the published brief (D-025). Held until the brief's remaining wording (D-030) is settled and the brief is shared.
