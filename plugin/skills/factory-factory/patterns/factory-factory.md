# The Abstract Factory Factory

> The blank template. Fill in all twelve parts and a working factory comes out the other end. Leave one out and you get the defect listed under it.

Every pattern in this catalog uses the same twelve numbered sections, so you can compare factories side by side, fork one, or start here from nothing.

## 00 · The Hammer Test

Answer this first: **do you need a factory, or do you need a hammer?**

A factory pays off only when all three are true:

- [ ] You will make the **same kind of thing** many times (dozens at least, not three).
- [ ] Each unit is **specifiable**: you can write down what "good" looks like before you start.
- [ ] Making one by hand costs more than **building and running** the line.

If any box stays empty, buy the hammer. Build the spice rack. Come back when you have built forty spice racks.

## 01 · Charter

What does this factory make, for whom, and why does it need to be a factory?

- **Product:** one sentence. A noun, not a verb.
- **Customer:** who receives each unit.
- **Unit of output:** what counts as one finished thing.
- **Throughput target:** how many units per day or week.
- **Out of scope:** what this factory refuses to make.

*Missing it:* a factory that makes everything makes nothing. It runs around the clock and nobody can say what it's for.

## 02 · Raw Materials

What goes in at the loading dock?

- **Sources:** where inputs come from (tickets, feeds, documents, events, people).
- **Format:** what shape they arrive in.
- **Volume:** how much per day, and how bursty.
- **Provenance:** how you know each input is genuine and allowed to be used.

*Missing it:* the line starves. Stations sit idle, still burning budget.

## 03 · Intake

How does a raw input become a work order?

- **Trigger:** schedule, event, or request.
- **Work order fields:** the minimum a unit needs to start.
- **Triage:** what gets rejected, deduplicated or deprioritized at the door.
- **Queue:** where accepted work waits, and in what order.

*Missing it:* work arrives by shouting. Whoever yells loudest gets built.

## 04 · Blueprint

What does a good finished unit look like, written down before any work starts?

- **Spec format:** the template every unit is made against.
- **Acceptance criteria:** testable statements, not vibes.
- **Examples:** two or three golden units to copy.
- **Anti-examples:** what a plausible-looking bad unit looks like.

*Missing it:* every unit comes out different, and QA can't fail anything because nothing was promised.

## 05 · Stations

The steps on the line. One job per station.

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

Keep each station small enough that you can rerun it alone when it fails.

*Missing it:* there's one big station called "magic". When it breaks, everything breaks.

## 06 · Tooling

What does each worker have in its hands?

- **Tools:** APIs, CLIs, MCP servers, scripts.
- **Instructions:** prompts, skills, runbooks, style guides.
- **Models:** which model at which station, and why that one.
- **Jigs:** templates and fixtures that make the right thing the easy thing.

*Missing it:* workers do everything by hand. You have built a very expensive person.

## 07 · Foreman

Who decides what runs next?

- **Orchestration:** pipeline, DAG, queue workers, or a supervising agent.
- **Routing:** which unit goes to which station or worker.
- **Retries:** what happens when a station fails (retry, reroute, park, escalate).
- **Concurrency:** how many units run on the line at once.

*Missing it:* stations run in whatever order they wake up, and half-finished units pile up between them.

## 08 · Quality Gate

How does a unit earn the right to leave the building?

- **Checks:** tests, evals, linters, reviewers, each tied to an acceptance criterion in 04.
- **Gate owner:** who or what can say no.
- **Reject path:** where failed units go (rework station, scrap, human review).
- **Sampling:** what fraction gets a human look even when every check passes.

*Missing it:* you now make hammers out of cheese, at scale.

## 09 · Shipping Dock

How do finished units reach the customer?

- **Destination:** repo, feed, inbox, index, store, API.
- **Packaging:** format, metadata, changelog, provenance note.
- **Release rule:** automatic, batched, or approved.
- **Rollback:** how to recall a bad unit after it ships.

*Missing it:* finished goods stack up in the warehouse. Nobody receives them and nobody knows they exist.

## 10 · Ledger

What gets written down every time the line runs?

- **Run log:** every unit, every station, pass or fail, timestamps.
- **Cost:** spend per unit and per station (tokens, compute, human minutes).
- **Traces:** enough to replay a failure.
- **Dashboard:** the one page you look at to see if the factory is healthy.

*Missing it:* nobody knows what the factory costs, what ran, or what failed last Tuesday.

## 11 · Feedback Loop

How does what happens after shipping change what gets built next?

- **Signal:** what you measure downstream (usage, clicks, bug reports, complaints, revenue).
- **Return path:** which part the signal updates (blueprint, tooling, intake rules, gate).
- **Cadence:** how often someone (or something) reviews and retunes.
- **Regression set:** failures that become permanent test cases in 08.

*Missing it:* the factory makes exactly the same mistakes, faster, forever.

## 12 · Governor

What stops the factory?

- **Budget:** hard caps per run, day and month.
- **Rate limits:** max units in flight; max external calls.
- **Human approvals:** which actions always need a person (spend, external sends, deletes).
- **Kill switch:** one command that stops the line, and who may use it.

*Missing it:* it runs all weekend, and the invoice arrives Monday.

---

## Assembly check

A factory is ready to switch on when:

- [ ] 00 says yes, you need a factory.
- [ ] Every acceptance criterion in 04 has a check in 08.
- [ ] Every station in 05 has its tooling in 06 and a failure path in 07.
- [ ] 10 records enough to explain any unit that 08 rejected.
- [ ] 11 points at a specific part it will change.
- [ ] 12 can stop the line in under a minute.
