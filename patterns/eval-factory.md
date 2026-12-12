# Eval Factory

> The factory that builds quality gates for your other factories. Turns failures and specs into test cases, judges and scorecards.

## 00 · The Hammer Test

- [x] Same kind of thing many times: every factory needs a gate, and every gate needs test cases.
- [x] Specifiable: a test case is input + expected property + a way to check it.
- [x] Cheaper as a line: hand-writing evals is the step everyone skips.

Not a fit: if you have one prompt and ten examples, write a spreadsheet.

## 01 · Charter

- **Product:** versioned eval suites for a given factory station.
- **Customer:** the owners of other factories (their part 08).
- **Unit of output:** one eval suite version: cases + checks + baseline scores.
- **Throughput target:** a new or updated suite within a day of a reported failure.
- **Out of scope:** deciding what "good" means; that comes from the customer's blueprint (their part 04).

## 02 · Raw Materials

- **Sources:** the target factory's blueprint, its ledger of rejects, production traces, user complaints.
- **Format:** traces (input, output, metadata) and written criteria.
- **Volume:** tens to hundreds of new failures per week.
- **Provenance:** production data is scrubbed of personal information before it becomes a test case.

## 03 · Intake

- **Trigger:** a reject or complaint is tagged "make-eval", or a blueprint changes.
- **Work order fields:** station, criterion, failing example, expected behavior.
- **Triage:** dedupe against existing cases; cluster similar failures into one case family.
- **Queue:** by station, highest-cost failures first.

## 04 · Blueprint

- **Spec format:** each case: id, input, property under test, checker (exact / regex / code / model judge), severity.
- **Acceptance criteria:** the case fails on the version that produced the bug and passes on a known-good output; model judges agree with human labels ≥ 90% on a calibration set.
- **Examples:** a small, well-labeled golden set per station.
- **Anti-examples:** a judge prompt that rates everything 4/5.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Minimize | agent | failing trace | smallest input that still fails |
| 2 | Generalize | agent | minimized case | 3–5 variants |
| 3 | Checker | agent or human | case + criterion | checker code or judge prompt |
| 4 | Calibrate | script + human labels | judge | agreement score |
| 5 | Baseline | runner | suite | scores for current production version |

## 06 · Tooling

- **Tools:** an eval runner, trace store, PII scrubber, labeling UI.
- **Instructions:** the target's blueprint; a judge-prompt style guide.
- **Models:** the judge model is fixed per suite version so scores stay comparable.
- **Jigs:** case schema; a checker library (JSON schema, regex, citation-match).

## 07 · Foreman

- **Orchestration:** queue of eval work orders; suites rebuild nightly.
- **Routing:** by target station.
- **Retries:** an uncalibrated judge goes to a human instead of shipping.
- **Concurrency:** runs in batch off-peak.

## 08 · Quality Gate

- **Checks:** every case passes on a known-good output and fails on the known-bad one; judge calibration ≥ threshold; no PII.
- **Gate owner:** the target factory's owner approves suite changes.
- **Reject path:** back to station 3.
- **Sampling:** humans relabel 5% of judge calls monthly.

## 09 · Shipping Dock

- **Destination:** the target factory's part 08, as a versioned suite.
- **Packaging:** cases, checkers, baseline scorecard, changelog.
- **Release rule:** new suite versions are opt-in until the owner approves.
- **Rollback:** pin the previous suite version.

## 10 · Ledger

- **Run log:** every suite run: version, target version, pass rate per severity.
- **Cost:** spend per suite run; judge spend separate.
- **Traces:** per-case outputs, kept for diffing between runs.
- **Dashboard:** scorecards over time per station.

## 11 · Feedback Loop

- **Signal:** production failures that the suite did *not* catch.
- **Return path:** each escape becomes a case, and the escape rate is the eval factory's own metric.
- **Cadence:** weekly escape review.
- **Regression set:** this factory *is* the regression set.

## 12 · Governor

- **Budget:** monthly cap on judge spend.
- **Rate limits:** suites run at most nightly unless triggered by a release.
- **Human approvals:** any case built from production data; any judge used as a merge blocker.
- **Kill switch:** pin all targets to their last approved suite.
