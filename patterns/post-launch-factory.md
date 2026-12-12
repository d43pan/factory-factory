# Post-Launch Factory

> Turns a live product's signals into a steady stream of the right next actions: keep it healthy, find out who's using it, get it in front of more people, and learn what to build next.

## 00 · The Hammer Test

- [x] Same kind of thing many times: every week a live product throws off errors, costs, feedback, traffic and chores, and every product you launch needs the same checklist.
- [x] Specifiable: each action can name the signal that triggered it and the metric it should move.
- [x] Cheaper as a line: the sweep (dashboards, inboxes, logs, search console) is tedious, repeatable and easy to skip.

Not a fit: the first 48 hours after a big launch, when someone should just be watching. Run this factory from week one.

## 01 · Charter

- **Product:** closed post-launch actions, plus one weekly operating review per product.
- **Customer:** the product's owner, and through them its users.
- **Unit of output:** one action, either done or decided not to do, each linked to the signal that triggered it and the metric it should move.
- **Throughput target:** one sweep per product per week; routine actions closed the same week.
- **Out of scope:** new features bigger than about two days (those go to the software factory as tickets); changes to pricing; any public statement without a human.

## 02 · Raw Materials

The sweep reads seven areas. A product isn't "live" until each one has at least one source.

| Area | Typical sources |
|------|-----------------|
| Health | uptime checks, error tracker, latency, failed jobs |
| Safety | dependency alerts, TLS expiry, backup restore test, secrets scan |
| Usage | analytics funnel, active users, retention cohorts |
| Voice of the user | support inbox, feedback widget, app reviews, social mentions |
| Distribution | search console, link previews, directory and store listings, referrers |
| Money | hosting and API costs, revenue, cost per active user |
| Learning | running experiments, open hypotheses, last week's decisions |

- **Format:** an exported snapshot per area per week (numbers + the raw items behind them).
- **Volume:** tens to hundreds of items per product per week.
- **Provenance:** read-only credentials for every source; user messages are scrubbed of personal details before agents see them.

## 03 · Intake

- **Trigger:** weekly schedule, plus alerts that can't wait (site down, cert expiring within 7 days, cost spike over 2× the weekly average).
- **Work order fields:** product, area, signal (with link), suspected cause, proposed action, metric it should move, effort estimate.
- **Triage:** merge duplicates (one root cause, many errors); drop signals under a noise floor; anything over ~2 days of work becomes a ticket for another factory.
- **Queue:** alerts first, then by expected impact ÷ effort.

## 04 · Blueprint

- **Spec format:** *Signal → Diagnosis → Action → Metric → Check date.*
- **Acceptance criteria:** every action names its metric and when to check it; every "won't do" states why; the weekly review fits on one screen and starts with what changed since last week.
- **Examples:**
  - *Signal:* 38% of signups never verify email. *Action:* resend after 24h with a plainer subject. *Metric:* verification rate. *Check:* in 14 days.
  - *Signal:* link previews on LinkedIn show no image. *Action:* add an `og:image` tag. *Metric:* referral clicks from LinkedIn. *Check:* in 30 days.
- **Anti-examples:** "improve onboarding" (no signal, no metric); a review that's 40 charts and no decisions.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Sweep | scripts + agent | the seven sources | weekly snapshot per area |
| 2 | Diagnose | agent | snapshot + last week's snapshot | signals with likely causes |
| 3 | Prioritize | agent | signals | ranked work orders (impact ÷ effort) |
| 4 | Act | agent for routine, human for the rest | work order | done change, or a draft waiting for approval |
| 5 | Verify | script + agent | closed actions past their check date | moved / didn't move / inconclusive |
| 6 | Review writer | agent | all of the above | one-screen weekly operating review |

Routine actions station 4 may do alone: dependency patch bumps that pass CI, renewing certs, fixing broken links, adding missing meta tags, answering FAQ-type support mail from approved answers (as drafts).

## 06 · Tooling

- **Tools:** read-only APIs for uptime, errors, analytics, search console, billing; the repo with CI; the support inbox (draft-only).
- **Instructions:** a "live product checklist" per stack; the product's charter and target metrics; approved support answers.
- **Models:** small model for sweep summaries; stronger model for diagnose and the weekly review.
- **Jigs:** the snapshot schema; the work-order template; a review template whose first section is "what changed".

## 07 · Foreman

- **Orchestration:** a weekly run per product (sweep → diagnose → prioritize → act → verify → review), plus an alert path that skips straight to prioritize.
- **Routing:** by area; anything bigger than two days becomes a ticket in the software factory, anything public goes to a human.
- **Retries:** a source that fails to load is reported as a gap in the review, never silently skipped.
- **Concurrency:** products run in parallel; at most 3 open routine changes per product.

## 08 · Quality Gate

- **Checks:** every action has signal + metric + check date; routine changes pass CI; drafts quote the user message they answer; the review lists every area, even quiet ones.
- **Gate owner:** the product owner approves the weekly review and anything non-routine.
- **Reject path:** rejected actions get a reason and become "won't do" with that reason.
- **Sampling:** the owner reads one routine action's diff each week.

## 09 · Shipping Dock

- **Destination:** routine fixes merge through the normal deploy; drafts land in the inbox or the post queue; the review goes wherever the owner reads (terminal, email, doc).
- **Packaging:** each action links to its signal and its check date.
- **Release rule:** routine = automatic after CI; everything else approved.
- **Rollback:** revert the change; verify station marks the action "reverted" with the reason.

## 10 · Ledger

- **Run log:** sweeps run, signals found, actions taken / drafted / declined, per product per week.
- **Cost:** spend per sweep; hours of human time per week.
- **Traces:** each week's snapshot kept, so diagnose can compare and you can look back.
- **Dashboard:** per product: the seven areas green/amber/red, actions closed, actions that moved their metric.

## 11 · Feedback Loop

- **Signal:** the verify station's results: which kinds of action actually moved their metric.
- **Return path:** action types that keep not moving anything drop in priority (03); new failure kinds add lines to the live-product checklist (06); a recurring signal becomes a ticket to fix the root cause instead of an action every week.
- **Cadence:** monthly look across all products.
- **Regression set:** every incident adds a check to the sweep so the same thing is caught earlier next time.

## 12 · Governor

- **Budget:** per-product monthly cap on model spend; the sweep shrinks to Health + Safety when the cap is near.
- **Rate limits:** at most 3 routine changes per product per week; no more than one outbound message per user per week.
- **Human approvals:** any public post, any message to a user, pricing, deleting data, anything that costs money.
- **Kill switch:** disable the weekly trigger per product; alerts keep running unless they're switched off too.
