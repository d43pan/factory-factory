# Research Factory

> Turns questions into sourced briefs: search, read, extract, synthesize, and show the receipts.

## 00 · The Hammer Test

- [x] Same kind of thing many times: competitor scans, market sizing, literature reviews, due-diligence checklists, "what does the law say in each of these 40 towns".
- [x] Specifiable: a brief template with required sections and a citation rule.
- [x] Cheaper as a line: the reading is the cost, and it parallelizes.

Not a fit: a single question you could answer with one good search.

## 01 · Charter

- **Product:** a research brief answering one question, every claim sourced.
- **Customer:** the person or agent who asked.
- **Unit of output:** one brief.
- **Throughput target:** briefs within 24 hours of the question.
- **Out of scope:** questions that need primary research (interviews, experiments); paywalled sources the team has no license for.

## 02 · Raw Materials

- **Sources:** web search, internal docs, databases, public records.
- **Format:** URLs, PDFs, tables.
- **Volume:** 20–200 documents per brief.
- **Provenance:** every source recorded with URL, retrieval date and a quote.

## 03 · Intake

- **Trigger:** a question submitted through a form or ticket.
- **Work order fields:** question, why it's being asked, decision it informs, depth (scan / standard / deep), deadline.
- **Triage:** reject questions with no decision attached; split compound questions.
- **Queue:** by deadline, then depth.

## 04 · Blueprint

- **Spec format:** brief template: answer first, confidence, key findings, evidence table, gaps, sources.
- **Acceptance criteria:** every finding has at least one quote-backed source; conflicting sources are shown, not averaged; gaps are named.
- **Examples:** two past briefs rated "decision-ready".
- **Anti-examples:** a confident summary of one blog post; a brief that hedges every sentence.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Plan | agent | question | sub-questions + search plan |
| 2 | Gather | parallel search agents | sub-questions | source list with quotes |
| 3 | Extract | agents | sources | evidence table rows |
| 4 | Synthesize | strong model | evidence table | draft brief |
| 5 | Verify | separate agent | draft + table | flagged unsupported claims |

## 06 · Tooling

- **Tools:** search APIs, a fetcher that saves page snapshots, PDF extraction, internal doc search.
- **Instructions:** the brief template, a source-quality rubric (primary > secondary > aggregator).
- **Models:** cheap models for gather and extract in parallel; strongest for synthesize.
- **Jigs:** evidence-table schema (claim, quote, URL, date, source type).

## 07 · Foreman

- **Orchestration:** plan, then fan-out gather/extract per sub-question, then fan-in.
- **Routing:** depth sets how many sub-questions and sources.
- **Retries:** dead links retried via an archive; empty sub-questions are reported as gaps, not padded.
- **Concurrency:** up to 10 gatherers per brief.

## 08 · Quality Gate

- **Checks:** every claim maps to an evidence row; every evidence row has a quote that appears in the snapshot; no source older than the brief's freshness window unless flagged.
- **Gate owner:** the verify station; a human for "deep" briefs.
- **Reject path:** unsupported claims are cut or sent back to gather.
- **Sampling:** a human spot-checks 3 random citations per brief.

## 09 · Shipping Dock

- **Destination:** the requester's inbox or a shared docs folder.
- **Packaging:** brief + evidence table + snapshots.
- **Release rule:** automatic for scans; human-approved for deep briefs.
- **Rollback:** issue a revised brief with a change note.

## 10 · Ledger

- **Run log:** sub-questions, sources found, sources used, time, outcome.
- **Cost:** spend per brief by depth.
- **Traces:** the full evidence table and snapshots, kept.
- **Dashboard:** briefs delivered, on-time rate, citation spot-check pass rate.

## 11 · Feedback Loop

- **Signal:** did the brief inform the decision? requester rating; later-discovered errors.
- **Return path:** errors update the source-quality rubric; low ratings refine the template.
- **Cadence:** monthly.
- **Regression set:** known-answer questions that every template change must still get right.

## 12 · Governor

- **Budget:** per-brief cap by depth.
- **Rate limits:** per-domain fetch limits; respect robots.
- **Human approvals:** contacting anyone; buying data.
- **Kill switch:** stop the queue; in-flight briefs ship as partial with gaps marked.
