# Content Factory

> Turns a calendar of topics into drafted, fact-checked, edited pieces in a house voice, with an editor signing off on every one.

## 00 · The Hammer Test

- [x] Same kind of thing many times: explainers, product pages, release notes, help articles, episode summaries.
- [x] Specifiable: a style guide, a structure template and source material exist for each type.
- [x] Cheaper as a line: drafting and fact-checking dominate the editor's time today.

Not a fit: opinion, personal essays, anything whose value is that one particular person wrote it.

## 01 · Charter

- **Product:** publish-ready pieces of a fixed set of types.
- **Customer:** the publication's readers; the editor is the first customer.
- **Unit of output:** one piece, approved by an editor.
- **Throughput target:** 5–15 pieces per week.
- **Out of scope:** opinion, interviews, anything without a source pack.

## 02 · Raw Materials

- **Sources:** an editorial calendar, a source pack per piece (docs, transcripts, data, links), the style guide.
- **Format:** calendar row + a folder of sources.
- **Volume:** a few new briefs per day.
- **Provenance:** every source in the pack is something the publication may cite.

## 03 · Intake

- **Trigger:** a calendar row moves to "ready".
- **Work order fields:** type, working title, audience, angle, length, deadline, source pack link.
- **Triage:** no source pack, no work order.
- **Queue:** ordered by deadline.

## 04 · Blueprint

- **Spec format:** one structure template per content type (sections, length, required elements).
- **Acceptance criteria:** every factual claim cites the pack; follows the style guide's banned-words list; within ±10% of target length; headline under 70 characters.
- **Examples:** three past pieces per type the editor calls "exactly right".
- **Anti-examples:** a draft that sounds right but cites nothing; listicle padding.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Outline | agent | brief + sources | outline with a source per point |
| 2 | Draft | agent | outline + style guide | draft |
| 3 | Fact-check | separate agent | draft + sources | claim table: supported / unsupported |
| 4 | Line edit | agent | draft + claim table | revised draft |
| 5 | Editor review | human | revised draft | approve / send back with notes |

## 06 · Tooling

- **Tools:** document store for source packs, a citation checker, the CMS API (draft-only).
- **Instructions:** style guide, structure templates, the editor's notes file.
- **Models:** strong model for draft and fact-check; the fact-checker never sees the drafter's reasoning.
- **Jigs:** a claim-table schema; a CMS draft template.

## 07 · Foreman

- **Orchestration:** linear pipeline per piece; the editor's queue is the bottleneck by design.
- **Routing:** content type picks the template.
- **Retries:** fact-check failures loop back to Draft once, then park for the editor.
- **Concurrency:** no more drafts in flight than the editor can review in two days.

## 08 · Quality Gate

- **Checks:** zero unsupported claims; style lint; length; plagiarism / similarity check.
- **Gate owner:** the editor. Always.
- **Reject path:** editor notes go back to station 4; structural rejects go back to station 1.
- **Sampling:** 100% human review.

## 09 · Shipping Dock

- **Destination:** CMS as a scheduled post.
- **Packaging:** headline, dek, body, sources list, tags, an internal note on what was AI-drafted.
- **Release rule:** editor schedules it.
- **Rollback:** unpublish + correction note per the corrections policy.

## 10 · Ledger

- **Run log:** brief → outline → draft → checks → editor decision, with timestamps.
- **Cost:** model spend per piece; editor minutes per piece.
- **Traces:** claim table archived with every published piece.
- **Dashboard:** pieces shipped, editor minutes per piece trend, corrections issued.

## 11 · Feedback Loop

- **Signal:** editor notes, corrections, reader engagement by content type.
- **Return path:** repeated editor notes become style-guide lines; corrections become fact-check test cases; weak content types leave the charter.
- **Cadence:** monthly style-guide update.
- **Regression set:** every correction is a claim the fact-checker must catch.

## 12 · Governor

- **Budget:** per-piece spend cap.
- **Rate limits:** drafts in flight ≤ editor capacity.
- **Human approvals:** publishing, always.
- **Kill switch:** pause the calendar trigger.
