# The 13 parts of a factory

Every factory has these parts, in this order. A missing part is a defect: the "if it's missing" line says
what goes wrong. (Kept in step with `PARTS` in the site's `app.js`.)

The parts fall into three rows: **Define** (01–04), **Make** (05–08), **Run & learn** (09–12).
00 is the valve before the hopper.

## 00 · The Hammer Test
A factory pays off only when you make the same specifiable thing many times and the line costs less than doing
it by hand.
- Asks: Will you make this dozens of times? Can you write down what good looks like first? Is the line cheaper
  than a person with a hammer?
- Include a "Not a fit:" line: the cases this factory should refuse.
- If it's missing: you build a hammer factory factory to make one spice rack.

## 01 · Charter
What the factory makes, for whom, what counts as one finished unit, and what it refuses to make.
- Asks: product (as a noun), customer, unit of output, throughput target, out of scope.
- If it's missing: a factory that makes everything makes nothing.

## 02 · Raw Materials
What arrives at the loading dock: sources, format, volume, and how you know each input is genuine and allowed.
- Asks: sources, format, volume and burstiness, provenance.
- If it's missing: the line starves, and idle stations still burn budget.

## 03 · Intake
How a raw input becomes a work order: trigger, required fields, triage at the door, and the queue it waits in.
- Asks: trigger, work order fields, triage and dedupe, queue order.
- If it's missing: work arrives by shouting, and whoever yells loudest gets built.

## 04 · Blueprint
What a good finished unit looks like, written down before work starts.
- Asks: spec format, acceptance criteria (each one testable), golden examples, anti-examples.
- If it's missing: every unit comes out different, and QA can't fail anything because nothing was promised.

## 05 · Stations
The steps on the line. Each station has one job, one worker (agent, script or human), a defined input and
output, and can be rerun alone. Write them as a table: `| # | Station | Worker | Input | Output |`.
- If it's missing: one big station called "magic"; when it breaks, everything breaks.

## 06 · Tooling
What each worker has in its hands: tools and APIs, instructions and skills, which model at which station, and
jigs (templates, schemas, fixtures) that make the right thing easy.
- If it's missing: workers do everything by hand, and you have built a very expensive person.

## 07 · Foreman
Who decides what runs next: the pipeline or DAG, routing, what happens on failure (retries, escalation), and
how many units are on the line at once.
- If it's missing: stations run in whatever order they wake up, and half-finished units pile up.

## 08 · Quality Gate
How a unit earns the right to leave: a check for each acceptance criterion in 04, someone who can say no, a
reject path, and a human sampling rate.
- If it's missing: you now make hammers out of cheese, at scale.

## 09 · Shipping Dock
How finished units reach the customer: destination, packaging, release rule, and how to recall a bad one.
- If it's missing: finished goods stack up in the warehouse, and nobody knows they exist.

## 10 · Ledger
What gets written down every run: a log of every unit and station, cost per unit, traces to replay failures,
and one health dashboard.
- If it's missing: nobody knows what the factory costs, what ran, or what failed last Tuesday.

## 11 · Feedback Loop
How what happens after shipping changes what gets built next: a downstream signal, the part it updates, a
review cadence, and a growing regression set (every escaped defect becomes a test).
- If it's missing: the factory makes exactly the same mistakes, faster, forever.

## 12 · Governor
What stops the factory: hard budget caps (with numbers), rate limits, actions that always need a human
(spending, external sends, deletes), and a kill switch someone can pull in under a minute.
- If it's missing: it runs all weekend, and the invoice arrives Monday.

## Assembly check
A factory is ready to switch on when: 00 says yes; every acceptance criterion in 04 has a check in 08; every
station in 05 has its tooling in 06 and a failure path in 07; 10 records enough to explain any unit 08
rejected; 11 points at a specific part it will change; 12 can stop the line in under a minute.
