# Consulting Deck Factory

> Turns a decision brief and whatever research exists into a checked storyline spec, then renders an editable PowerPoint deck plus a source workbook with one sheet per slide.

## 00 · The Hammer Test

- [x] **Same kind of thing many times:** board decks, steering-committee updates, market-entry cases — one to three a week, not one a year.
- [x] **Specifiable:** the whole deck is one JSON storyline spec with a schema, and "good" is a list of rules a script can fail.
- [x] **Cheaper as a line:** the rules, the slide-type catalog, the checker and the renderer already exist; the line only fills the gap between brief and files.

Not a fit: a one-off keynote where the look is the deliverable, a deck whose argument nobody has decided yet, or a topic with no numbers and no way to get them.

## 01 · Charter

- **Product:** a deck-and-receipts pair — `<spec>.pptx` and `<spec>-sources.xlsx`.
- **Customer:** the partner or executive who presents it; the second reader is the reviewer who checks the numbers.
- **Unit of output:** one spec file rendered into one deck plus one workbook.
- **Throughput target:** 1–3 decks a week; 30–60 slides when the mode is a deep deck.
- **Out of scope:** primary research design, legal or compliance sign-off, and any firm's template, colors or fonts.

## 02 · Raw Materials

- **Sources:** the brief, uploaded files (memo, spreadsheet, draft deck), public data (Census, Federal Reserve, press releases), and numbers only the user has.
- **Format:** prose, PDFs, spreadsheets, URLs. Each number arrives as value, unit, period, source, URL and a verbatim excerpt.
- **Volume:** 10–50 numbers for a normal deck; the 44-slide example carries 165 sourced numbers.
- **Provenance:** `user_provided`, web with URL and excerpt, or `derived` with a formula over sourced cells. Anything else is not a number yet.

## 03 · Intake

- **Trigger:** `/hire-your-mck` in Claude Code, or the same brief written plainly in Claude.ai.
- **Work order fields:** mode, audience and the decision they face, where the material is, theme, length, deadline.
- **Triage:** a decision with several open questions behind it → deep deck; no material and the story first → ghost deck; one message → single slide; a finished analysis → compile. A brief with no decision and no audience goes back to the requester.
- **Queue:** one deck per user at a time; the checkpoint-1 answers are the ticket, and nothing starts before they exist.

## 04 · Blueprint

- **Spec format:** one JSON file against `storyline.schema.json` — `meta`, `storyline` (governing thought, 3–5 exec items), `sections`, `slides`, `data_points`, `sources`.
- **Acceptance criteria:**
  - `check.py` exits 0 with zero fails.
  - Every number in a title also appears on that slide.
  - No sidebar or callout reuses a data point the exhibit already shows.
  - Every `calc` recomputes to the value it claims.
  - Every estimate carries its assumptions and a basis on the slide.
  - No calculation slide that is a single operation (A ÷ B = C).
  - Titles are 25 words or fewer, and a count word ("three levers") matches the number of elements.
  - `render.py` reports no overflow and no body text shrunk below 12 pt.
  - The executive summary fits at full size, not by shrinking.
  - Every number is sourced or shown as "?" with an `ILLUSTRATIVE — DATA NEEDED` sticker.
- **Examples:** `cobalt-ledger.json` (8 content slides) and `cobalt-ledger-deep.json` (44 slides, 165 numbers), both passing.
- **Anti-examples:** a title that just recites the chart's values instead of saying what they mean; a "calculation" slide that is one division; a slide with a number and no row in the workbook.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Mode triage | agent + multiple-choice prompts | brief | mode, audience, theme, material plan |
| 2 | Storyline | agent, routed by [`plugin/skills/hire-your-mck/references/archetypes.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/archetypes.md) | brief + mode | governing thought, exec summary, action titles, one archetype per slide |
| 3 | Data sourcer | agent, files first then web | titles + archetypes | data points with value, unit, period, source, excerpt |
| 4 | Calculator | agent + `calc` | derived numbers | formula, inputs, live Excel formula |
| 5 | Spec writer | agent | everything above | one spec JSON |
| 6 | Checker | script, [`plugin/skills/hire-your-mck/scripts/check.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/check.py) | spec | pass/fail list with rule codes |
| 7 | Source verifier | script + network, [`plugin/skills/hire-your-mck/scripts/verify.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/verify.py) | spec | each URL re-opened, each excerpt found or not |
| 8 | Renderer | script, [`plugin/skills/hire-your-mck/scripts/render.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/render.py) | checked spec | pptx + xlsx, overflow report from [`plugin/skills/hire-your-mck/scripts/renderer/measure.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/renderer/measure.py) |

Keep each station small enough to rerun alone: a failed title is station 2, a failed excerpt is station 3, a failed formula is station 4.

## 06 · Tooling

- **Tools:** `python-pptx`, `openpyxl`, `jsonschema`, `pillow` (measures text with the real fonts), `pymupdf` when sources are PDFs.
- **Instructions:** [`plugin/skills/hire-your-mck/references/principles.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/principles.md) always (B rules beat A, A beats G); [`plugin/skills/hire-your-mck/references/style.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/style.md) for titles, units and density; [`plugin/skills/hire-your-mck/references/spec-guide.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/spec-guide.md) for the JSON fields.
- **Models:** the strongest model at station 2 (the storyline and the titles carry the deck); a cheaper model for spec assembly and packaging.
- **Jigs:** the example specs under [`plugin/skills/hire-your-mck/examples/cobalt-ledger.json`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/examples/cobalt-ledger.json), the seven themes in [`plugin/skills/hire-your-mck/scripts/templates/themes.json`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/templates/themes.json), and the schema itself.

## 07 · Foreman

- **Orchestration:** the spec file is the pipeline. Build it section by section, checking each one as it lands — a spec of fifty slides drafted in a single pass is painful to repair.
- **Routing:** the mode picks the reference file — [`plugin/skills/hire-your-mck/references/deep-deck.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/deep-deck.md) for deep decks, [`plugin/skills/hire-your-mck/references/compile.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/compile.md) for a finished analysis — and the title's comparison type picks the archetype.
- **Retries:** a fail goes back to the station that owns the rule, three passes maximum, then the unit is parked with the fail list and a human is asked.
- **Concurrency:** one deck per user; a deep deck runs section by section, never all slides at once.
- **Checkpoints:** three stops (four in a deep deck) — brief, storyline approval, data gaps. Every question is multiple choice, 2–4 options, the recommendation first and marked.

## 08 · Quality Gate

- **Checks:** each criterion in 04 has a named check — `check.py` for schema, title length (A-03), title numbers, repeated data points (B-05), `calc` recomputation and estimate basis (B-08), one-step calculations (B-13), count words; `verify.py` for excerpt match; `measure.py` for overflow and the 12 pt floor; a human for the exec-summary fit and the "?" stickers.
- **Gate owner:** `check.py` exit code 1 blocks the renderer outright; a human approves the storyline at checkpoint 2 before any data work starts.
- **Reject path:** the fail list goes back to the owning station; a second failure on the same rule parks the deck with its spec and check output.
- **Sampling:** every deck gets a human read of the titles alone; one deck in five gets a full number audit against the workbook.

## 09 · Shipping Dock

- **Destination:** the user's working directory, as `<spec>.pptx` and `<spec>-sources.xlsx`.
- **Packaging:** the workbook has an Index sheet, one sheet per content slide (`p3`, `p4`, …), a Calculations sheet of live formulas, and a Sources sheet; the delivery note lists untraceable numbers and every placeholder.
- **Release rule:** automatic once the checks pass and the checkpoints are answered; compile mode adds a corrections log with was / now / why / evidence / affected slides.
- **Rollback:** edit the spec and re-render. The spec is the source of truth; a hand-edited pptx is not.

## 10 · Ledger

- **Run log:** spec id, mode, stations run, fail and warn counts on the first and final check, render warnings, time from brief to files.
- **Cost:** tokens per deck and per station; human minutes at each checkpoint.
- **Traces:** the spec plus the check output is the replay — a rejected deck can be re-run exactly.
- **Dashboard:** decks shipped, fails on first draft, share of numbers sourced, overflow warnings, median time to delivery.

## 11 · Feedback Loop

- **Signal:** which slides the user edits after delivery, which warnings recur across decks, and the entries in [`docs/feedback-log.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/docs/feedback-log.md).
- **Return path:** a recurring title shape becomes a line in `style.md`; a slide type that keeps getting hand-built becomes a row in `archetypes.md`; a false fail becomes a rule change in `check.py`.
- **Cadence:** a monthly read of the feedback log, plus a look at every deck that was parked.
- **Regression set:** every spec in `examples/` must keep passing `check.py`; each bug becomes a small test spec.

## 12 · Governor

- **Budget:** a token cap per deck and a cap on web fetches per deck.
- **Rate limits:** one render at a time; 60 slides maximum; no more than three check passes per station.
- **Human approvals:** the storyline (checkpoint 2), any number kept as an unverified estimate, and any correction to the source's own arithmetic.
- **Kill switch:** stop before render — the spec on disk is the checkpoint, and anyone on the team may stop the run.

---

## Assembly check

- [ ] 00 says yes, you need a factory.
- [ ] Every acceptance criterion in 04 has a check in 08.
- [ ] Every station in 05 has its tooling in 06 and a failure path in 07.
- [ ] 10 records enough to explain any unit that 08 rejected.
- [ ] 11 points at a specific part it will change.
- [ ] 12 can stop the line in under a minute.

## Sources

Built from [brianlee0113/hire-your-mck](https://github.com/brianlee0113/hire-your-mck/tree/2b393bc611f60e5f052c3ccb0157936045c11f8b) by brianlee0113, at commit `2b393bc` (links are pinned to it). This pattern paraphrases the repo; the files below hold the exact rules.

| Part | File | What it shows |
|---|---|---|
| 04 | [`plugin/skills/hire-your-mck/scripts/storyline.schema.json`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/storyline.schema.json) | the spec fields every deck must fill |
| 04 | [`plugin/skills/hire-your-mck/examples/cobalt-ledger-deep.json`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/examples/cobalt-ledger-deep.json) | a 44-slide spec that passes QA |
| 05 | [`plugin/skills/hire-your-mck/scripts/check.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/check.py) | the QA rules and fail codes |
| 05 | [`plugin/skills/hire-your-mck/scripts/verify.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/verify.py) | re-opens sources and matches excerpts |
| 05 | [`plugin/skills/hire-your-mck/scripts/render.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/scripts/render.py) | renders spec to pptx and xlsx |
| 06 | [`plugin/skills/hire-your-mck/references/principles.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/principles.md) | B/A/G rules the checker enforces |
| 06 | [`plugin/skills/hire-your-mck/references/archetypes.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/archetypes.md) | title-to-slide-type routing table |
| 06 | [`plugin/skills/hire-your-mck/references/style.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/style.md) | title length, units, density rules |
| 07 | [`plugin/skills/hire-your-mck/references/deep-deck.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/deep-deck.md) | seven-step workflow and four checkpoints |
| 09 | [`plugin/skills/hire-your-mck/references/compile.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/plugin/skills/hire-your-mck/references/compile.md) | how finished analyses are carried over |
| 11 | [`docs/feedback-log.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/docs/feedback-log.md) | logged feedback that retunes the rules |
