# Gap Analysis Factory

> Give it a topic and your project. It surveys what good looks like in that topic, takes stock of what your project actually has, and hands back a sourced list of gaps, ranked by what's worth closing.

## 00 · The Hammer Test

- [x] Same kind of thing many times: "how does my project stack up on accessibility / security / onboarding / SEO / pricing / agent-readiness" comes up for every project and every topic.
- [x] Specifiable: a gap is a claim with two halves, *the field expects X* (sourced) and *the project has / lacks X* (evidenced).
- [x] Cheaper as a line: the survey and the inventory are both reading jobs that run in parallel.

Not a fit: when you already know the gap and just need it fixed. Write the ticket.

## 01 · Charter

- **Product:** a gap analysis report for one topic × one project.
- **Customer:** the project owner deciding what to work on next.
- **Unit of output:** one report: a comparison matrix, a ranked gap list, and the evidence for both.
- **Throughput target:** a scan in an hour; a full report within a day.
- **Out of scope:** fixing the gaps (hand the top ones to the software or post-launch factory); judging topics that can't be checked from sources and the project's own artifacts.

## 02 · Raw Materials

- **The topic:** standards and specs, official guidance, well-regarded write-ups, competitor and peer projects, academic or industry surveys.
- **The project:** the repo, docs, the live site or app, analytics, the issue tracker, and the owner's stated goals.
- **Format:** URLs and PDFs on the topic side; files, pages and screenshots on the project side.
- **Volume:** 20–100 topic sources; the whole project, read selectively.
- **Provenance:** every topic source recorded with URL, date and a quote; every project finding recorded with a file path, URL or screenshot.

## 03 · Intake

- **Trigger:** a request naming the topic and the project.
- **Work order fields:** topic, project location(s), why you're asking (the decision it feeds), audience and stage of the project, depth (scan / full), any areas to skip.
- **Triage:** split topics that are really several ("growth" → acquisition, activation, retention); refuse if there's no way to see the project.
- **Queue:** by deadline.

## 04 · Blueprint

- **Spec format:** a report with these sections:
  1. **Bottom line:** the three gaps that matter most, and why.
  2. **What good looks like:** the dimensions of the topic, each with what's table stakes vs. what's leading practice, sourced.
  3. **Matrix:** dimension × status (**have** / **partial** / **missing** / **not applicable**), with evidence for each cell.
  4. **Ranked gaps:** for each gap, importance to *this* project's goals, effort, and a first step.
  5. **Strengths:** where the project is already ahead.
  6. **Not checked:** what couldn't be assessed, and why.
  7. **Sources.**
- **Acceptance criteria:** every dimension cites at least one source; every **have** points to where it is; every **missing** says where you looked; ranking uses the project's stated goals, not generic importance.
- **Examples:** two past reports the owner acted on.
- **Anti-examples:** a generic best-practices listicle with the project's name pasted in; a report that marks something "missing" because the search didn't look in the right folder.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Frame | agent | request | dimensions of the topic + the project's goals and stage |
| 2 | Survey | parallel research agents | dimensions | what good looks like per dimension, sourced, split into table stakes vs. leading |
| 3 | Inventory | agents with repo + browser access | project + dimensions | what the project has per dimension, with paths, URLs, screenshots |
| 4 | Compare | agent | survey + inventory | the matrix, every cell evidenced on both sides |
| 5 | Challenge | separate agent, fresh context | matrix | false gaps and false haves, rechecked against the project |
| 6 | Rank & write | strong model | checked matrix + goals | ranked gaps and the report |

Stations 2 and 3 run at the same time and must not see each other's output, so the survey isn't bent to flatter the project and the inventory isn't bent to match the survey.

## 06 · Tooling

- **Tools:** web search and fetch with page snapshots; repo search (grep, file tree, git log); a browser for the live site; read-only analytics.
- **Instructions:** the report template; a source-quality rubric (standards and primary docs over blog posts); a "where to look" list per kind of project (README, docs, config, CI, routes, the live page source).
- **Models:** cheap models for survey and inventory fan-out; strongest model for compare, challenge and the write-up.
- **Jigs:** dimension list schema; matrix cell schema (status, project evidence, topic source, confidence).

## 07 · Foreman

- **Orchestration:** frame → (survey ‖ inventory) → compare → challenge → rank & write.
- **Routing:** depth sets how many dimensions and sources; project type picks the "where to look" list.
- **Retries:** a dimension with no good sources is reported under "Not checked", not padded; a challenged cell goes back to inventory once.
- **Concurrency:** up to one survey agent and one inventory agent per dimension.

## 08 · Quality Gate

- **Checks:** every cell has evidence on both sides; every **missing** lists the places searched; every topic claim's quote appears in its snapshot; the top three gaps tie back to a stated project goal.
- **Gate owner:** the challenge station; for full reports, the owner reads the matrix before the ranking is final.
- **Reject path:** unsupported cells are marked "unknown" rather than guessed.
- **Sampling:** the owner spot-checks two **missing** cells per report, since false gaps are the most expensive mistake.

## 09 · Shipping Dock

- **Destination:** a markdown report in the project repo (`docs/gaps/<topic>-<date>.md`) or wherever the owner reads.
- **Packaging:** report + matrix as a table + source snapshots; the top gaps also written as draft tickets.
- **Release rule:** scans ship automatically; full reports after the owner's matrix check.
- **Rollback:** issue a corrected report; note the correction in the change log at the top.

## 10 · Ledger

- **Run log:** dimensions, sources found and used, cells per status, challenges raised and upheld.
- **Cost:** spend per report by depth.
- **Traces:** all snapshots and the search log kept, so any cell can be re-derived.
- **Dashboard:** reports delivered, false-gap rate (from owner spot-checks), share of top gaps that got acted on.

## 11 · Feedback Loop

- **Signal:** owner corrections ("we already have that", "that doesn't apply to us"), and which recommended gaps were actually closed.
- **Return path:** false gaps improve the "where to look" list (06); "doesn't apply" improves framing (station 1); gaps closed and re-scanned confirm the report was right.
- **Cadence:** re-run the same topic × project after the fixes land, so the next report shows progress against the last one.
- **Regression set:** known projects with known gaps that the factory must keep finding.

## 12 · Governor

- **Budget:** per-report cap by depth.
- **Rate limits:** per-domain fetch limits; respects robots and terms.
- **Human approvals:** running any tool that writes to the project; contacting anyone; paying for a report or dataset.
- **Kill switch:** stop the queue; a report in progress ships as partial with its "Not checked" section filled in.
