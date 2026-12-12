# Relevance Factory

> Turns a firehose of items (articles, podcasts, products, papers) into a ranked, explained shortlist for each reader, and gets better from what readers do with it.

## 00 · The Hammer Test

- [x] Same kind of thing many times: a ranked list, every day, for every reader or segment.
- [x] Specifiable: "relevant" can be written as a rubric plus labeled examples.
- [x] Cheaper as a line: no person can read the whole firehose daily.

Not a fit: one-off research questions (see the research factory), or a catalog small enough to curate by hand.

## 01 · Charter

- **Product:** a daily ranked shortlist per reader segment, each item with a one-line reason.
- **Customer:** readers of a newsletter, feed or app surface.
- **Unit of output:** one shortlist (10–20 items) for one segment for one day.
- **Throughput target:** every segment, every day, before 06:00 local.
- **Out of scope:** writing original content; ranking anything the factory can't read in full.

## 02 · Raw Materials

- **Sources:** RSS feeds, APIs, transcripts, catalog exports.
- **Format:** title, URL, published date, full text or transcript, source metadata.
- **Volume:** 10k–100k items per day.
- **Provenance:** an allow-list of sources; anything scraped respects robots and terms.

## 03 · Intake

- **Trigger:** hourly fetch, plus push for sources that support it.
- **Work order fields:** item id, canonical URL, text, source, timestamp.
- **Triage:** dedupe by canonical URL and near-duplicate text; drop items below a length floor; language filter.
- **Queue:** items wait in a table keyed by day; the daily run reads everything since the last cut.

## 04 · Blueprint

- **Spec format:** a relevance rubric per segment (topics in, topics out, freshness window, source mix).
- **Acceptance criteria:** at most 2 items from one source; nothing older than the freshness window; every item has a reason that names the segment's interest; no duplicates.
- **Examples:** a hand-curated "perfect day" shortlist for each segment.
- **Anti-examples:** a list that is all one breaking story; clickbait that matches keywords but not the rubric.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Enrich | script + small model | item text | entities, topics, embedding |
| 2 | Recall | vector + keyword search | segment profile | ~500 candidates |
| 3 | Score | model with rubric | candidate + rubric | score 0–5 + reason |
| 4 | Diversify | script | scored list | shortlist respecting source/topic caps |
| 5 | Explain | small model | shortlist | one-line reason per item |

## 06 · Tooling

- **Tools:** fetchers, a text extractor, an embedding model, a search index, the scoring prompt.
- **Instructions:** one rubric file per segment, versioned.
- **Models:** cheap model for enrich and explain; better model for score, run in batch.
- **Jigs:** a fixed scoring output schema (JSON) so station 4 never parses prose.

## 07 · Foreman

- **Orchestration:** a daily DAG: fetch → enrich (streaming) → per-segment recall → score → diversify → explain → publish.
- **Routing:** one branch of the DAG per segment.
- **Retries:** score batches retry twice; a segment that fails publishes yesterday's list marked stale rather than nothing.
- **Concurrency:** segments run in parallel; scoring is batched.

## 08 · Quality Gate

- **Checks:** schema valid; caps respected; freshness respected; an LLM judge spot-checks 10% of reasons against the rubric.
- **Gate owner:** the automated checks; an editor for new segments for their first two weeks.
- **Reject path:** a failed list falls back to the previous day's with a stale flag.
- **Sampling:** an editor reads one random segment's list per day.

## 09 · Shipping Dock

- **Destination:** the feed API, the newsletter tool, the app's "for you" surface.
- **Packaging:** ranked items with reason, score, rubric version, and run id.
- **Release rule:** automatic once the gate passes.
- **Rollback:** republish the previous run id.

## 10 · Ledger

- **Run log:** items fetched, kept, scored, shipped, per segment per day.
- **Cost:** model spend per segment per day; cost per shipped item.
- **Traces:** for any shipped item: its candidate rank, score, reason, and rubric version.
- **Dashboard:** per-segment click-through, stale-list count, cost per day.

## 11 · Feedback Loop

- **Signal:** clicks, saves, hides, "not interested", dwell time, unsubscribes.
- **Return path:** hides and "not interested" become anti-examples in the rubric; segment click-through decides which rubric changes survive.
- **Cadence:** weekly rubric review; monthly A/B of rubric versions.
- **Regression set:** every editor-flagged bad item becomes a labeled test case the scorer must get right.

## 12 · Governor

- **Budget:** daily cap on scoring spend; above it, score fewer candidates rather than overrun.
- **Rate limits:** per-source fetch limits; global concurrency on model calls.
- **Human approvals:** adding a source; launching a new segment.
- **Kill switch:** freeze publishing (serve last good list) with one flag.
