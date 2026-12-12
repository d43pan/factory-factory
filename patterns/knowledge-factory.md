# Knowledge Factory

> Turns scattered documents, chat threads and agent traces into maintained skills, domain facts and data-access guides that agents load as context — with the working agents flagging what's missing.

## 00 · The Hammer Test

- [x] Same kind of thing many times: agents answering the same recurring questions and drafting the same recurring documents (a weekly finance report, a GTM brief, a support answer) dozens of times a week.
- [x] Specifiable: you can write down what a good artifact looks like — a skill with steps and a script, a definition with a source and a date, a data-access note naming a real table and column.
- [x] Cheaper as a line: keeping this current by hand is a herculean effort that nobody sustains; a curator that reads traces and flags does it nightly.

Not a fit: knowledge that changes hourly (query it live instead of storing it), one-off research, and any attempt to document everything before agents start working.

**How to start:** pick one recurring workflow, watch where the agent struggles, and close that loop. Do not build the whole encyclopedia first.

## 01 · Charter

- **Product:** a maintained knowledge base of three artifact types — *skills* (procedures, instructions and scripts for doing the work the way the company expects), *domain knowledge* (definitions, policies and facts about products, customers, competitors and the organization), and *data-access guidance* (which sources to use, what lives where, how to query it).
- **Customer:** the agents that load it as context at their stations, and the humans who own each workflow.
- **Unit of output:** one artifact — a skill file, a domain note, or a data-access guide — committed with an owner, a source list and a last-verified date.
- **Throughput target:** 5–20 artifact changes per week, most of them small.
- **Out of scope:** the live data itself (rows in the warehouse, CRM records, prices), secrets and credentials. For fast-moving values the artifact is not the number — it is the instruction for reaching the raw data in BigQuery or Salesforce, stored as a skill like any other.

## 02 · Raw Materials

- **Sources:** Notion pages, Slack threads, GitHub repos, product docs, the trace store, flag reports filed by working agents, and the live back-and-forth when a human corrects an agent mid-session — e.g. the finance lead sitting with the agent to fix formatting issues on a report.
- **Format:** markdown, chat threads, trace JSON, flag records with a free-text description and an optional suggested fix.
- **Volume:** a handful of flags per agent per day; hundreds of traces per week to mine.
- **Provenance:** every artifact records which workspace or system it came from and who owns it; content from private channels or customer data does not get promoted without the owner's say-so.

## 03 · Intake

- **Trigger:** three of them — a working agent calls its flag tool, the nightly curator sweep starts, or a human files a request.
- **Work order fields:** what the agent was asked, what it could not find or found wrong, where it looked, a suggested correction if it has one, and a link to the trace.
- **Triage:** dedupe against the existing artifact index; drop flags that are really "the model was weak today"; anything about a value that changes daily becomes a data-access note, never a stored fact.
- **Queue:** agent flags first, then trace mining, then proactive sweeps of stale docs.

## 04 · Blueprint

- **Spec format:** one template per artifact type. *Skill:* name, when to use it, numbered steps, any script, owner. *Domain note:* term or policy, definition, source, date, which agents it applies to. *Data-access guide:* the question, the source system, the table and column, the query, known gotchas.
- **Acceptance criteria:** a fresh agent given only the artifact plus the task produces the expected output; every fact cites a source that resolves; the artifact is not a near-duplicate of an existing one; any table or column named is verified by a live query; a skill either has a runnable script or steps specific enough to follow without judgment calls; owner and last-verified date are set.
- **Examples:** two golden skills from the same workflow, one with a script and one pure prose, plus one domain note that is three sentences long.
- **Anti-examples:** a 3,000-word page that restates everything; a skill whose key step is "use best judgment"; a fact with no source and a date from two quarters ago; a data-access note pointing at a column that was renamed.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Flag collector | tool exposed to every working agent | agent stuck or seeing wrong info | flag record + trace link |
| 2 | Trace miner | cheap curator agent over the trace store | last night's traces | candidate gaps, ranked by repetition |
| 3 | Researcher | curator agent with read access to Notion, Slack, GitHub and the warehouse | flag or candidate gap | draft artifact + source list |
| 4 | Replay verifier | second agent, fresh context, never sees the draft's reasoning | draft artifact + the original task | pass/fail plus what still went wrong |
| 5 | Curator / editor | curator agent for skills, human domain owner for facts | verified draft | merged artifact with owner and date |
| 6 | Publisher | script | merged artifact | versioned file in the store, indexed, agents reload |

The curator at station 2 does not only read flags: it reads the traces themselves, so it catches the corrections a human made in passing — the finance lead's back-and-forth over report formatting shows up there even though nobody filed a ticket. Keep each station small enough that you can rerun it alone when it fails.

## 06 · Tooling

- **Tools:** read-only connectors to Notion, Slack, GitHub and the warehouse (BigQuery, Salesforce); the trace store; the flag tool wired into every production agent.
- **Instructions:** the three artifact templates, a house style guide for skills, and a short page on what counts as a citable source.
- **Models:** strongest model at Researcher and Replay verifier; cheap model at Trace miner and flag triage.
- **Jigs:** a frontmatter schema (owner, sources, last-verified, applies-to), a scratch agent harness for replay tests, and a skill scaffold with the sections pre-filled.

## 07 · Foreman

- **Orchestration:** a nightly curator run plus event-driven handling when a flag is marked urgent.
- **Routing:** flag type picks the path — wrong fact goes to a domain note, missing procedure to a skill, changed schema to a data-access guide.
- **Retries:** Researcher gets two passes; a second replay failure parks the artifact in a human queue with both traces attached.
- **Concurrency:** cap open artifacts per domain (say 5) so the base doesn't churn under the agents reading it.

## 08 · Quality Gate

- **Checks:** replay test with a fresh agent (criterion: artifact makes the task succeed); every cited source resolves; duplicate check against the index; live query confirms the named table and column; owner and last-verified date present; skill has a script or unambiguous steps.
- **Gate owner:** the domain owner signs off on facts and policies; the curator agent may merge a skill that passes replay on its own.
- **Reject path:** back to Researcher once, then parked as "needs human" with the failing replay transcript.
- **Sampling:** one in five auto-merged skills still gets a human read, chosen at random each week.

## 09 · Shipping Dock

- **Destination:** wherever your agents already read from — and this is the least important decision in the whole factory. Skill-format files in a GitHub repo, a single file in Notion, or OKF format in a context hub all work; pick one and move on.
- **Packaging:** frontmatter with owner, sources, last-verified date and which agents it applies to; a one-line changelog entry saying what changed and why.
- **Release rule:** skills publish automatically after replay passes; domain facts wait for the owner.
- **Rollback:** each agent pins a version of the base; revert the artifact commit and agents reload the previous version on next start.

## 10 · Ledger

- **Run log:** every flag, every artifact change, who or what approved it, and the trace that motivated it.
- **Cost:** curator tokens per night, human minutes per artifact, and the count of replay runs.
- **Traces:** keep the motivating trace for every artifact so a bad update can be replayed against the case that caused it.
- **Dashboard:** open vs closed flags, artifacts by type, replay pass rate, share of artifacts unverified for 90+ days, and agent task success rate per workflow.

## 11 · Feedback Loop

- **Signal:** agent task success, escalations to humans, the same flag recurring across agents, and corrections a human makes mid-session.
- **Return path:** a repeated flag becomes a new skill; a human correction becomes a domain note; schema drift becomes a data-access guide; artifacts that never get loaded get deleted.
- **Worked example:** an agent running a finance report hits a column that was renamed in BigQuery, works out the correct column on the fly, and files a flag suggesting the new name. Later that day the finance lead corrects its formatting and tells it to use a new header now required on all company documents. That night the curator reads the flag and the trace, sees both the schema fix and the header exchange, and updates the two skills — fetch the data with the new column, draft the report with the new header.
- **Cadence:** curator runs nightly; a human reviews parked flags and the dashboard once a week.
- **Regression set:** every wrong-fact flag becomes a replay test at station 4, so the same error cannot ship twice.

## 12 · Governor

- **Budget:** nightly cap on curator tokens; weekly cap on human review minutes.
- **Rate limits:** at most 20 artifact changes per night; at most 3 open flags per agent before it stops filing.
- **Human approvals:** any domain fact touching pricing, policy or legal; deleting an artifact; promoting content out of a private channel.
- **Kill switch:** disable the curator schedule and the flag tool in one command; anyone on the knowledge team may pull it.

---

## Assembly check

A factory is ready to switch on when:

- [ ] 00 says yes, you need a factory — and you have picked the one recurring workflow to start with.
- [ ] Every acceptance criterion in 04 has a check in 08.
- [ ] Every station in 05 has its tooling in 06 and a failure path in 07.
- [ ] 10 records enough to explain any artifact that 08 rejected.
- [ ] 11 points at a specific part it will change.
- [ ] 12 can stop the line in under a minute.

## Sources

Inspired by [hwchase17](https://x.com/hwchase17/status/2124181216719151585). This pattern paraphrases the original; read it for the author's own words.
