# Software Factory

> Turns well-specified tickets into reviewed, merged pull requests, using coding agents at the stations and humans at the gate.

## 00 · The Hammer Test

- [x] Same kind of thing many times: small, well-scoped changes (bug fixes, dependency bumps, CRUD endpoints, copy edits).
- [x] Specifiable: each ticket can state the behavior change and how to test it.
- [x] Cheaper as a line: the review, CI and deploy plumbing already exists; agents fill the gap between ticket and PR.

Not a fit: greenfield architecture, ambiguous product questions, anything where the spec *is* the work.

## 01 · Charter

- **Product:** merged pull requests that close tickets.
- **Customer:** the team that owns the repository, and its users.
- **Unit of output:** one PR that closes one ticket.
- **Throughput target:** 10–30 PRs per week.
- **Out of scope:** schema migrations on production data, auth and payments code, anything without a test harness.

## 02 · Raw Materials

- **Sources:** the issue tracker (label `factory-ok`), failing CI on main, dependency update bots, error tracker issues.
- **Format:** ticket title, body, linked logs or stack traces.
- **Volume:** 5–20 per day, bursty after releases.
- **Provenance:** only tickets filed by team members or trusted bots; outside issues need a human to apply the label.

## 03 · Intake

- **Trigger:** the `factory-ok` label is applied.
- **Work order fields:** repo, ticket link, expected behavior, how to verify, files likely involved.
- **Triage:** reject tickets with no verification step; dedupe against open PRs; tickets over an estimated 300 changed lines go back to a human to split.
- **Queue:** FIFO per repo, priority label jumps the queue.

## 04 · Blueprint

- **Spec format:** the ticket rewritten as *Given / When / Then* plus the list of files allowed to change.
- **Acceptance criteria:** new or updated test fails before and passes after; CI green; diff stays within allowed files; no new dependencies without approval.
- **Examples:** link two exemplary past PRs from the repo.
- **Anti-examples:** a PR that "fixes" a test by deleting its assertion; a PR that reformats 40 unrelated files.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Spec writer | agent | ticket | Given/When/Then + allowed files |
| 2 | Reproducer | agent | spec | failing test |
| 3 | Implementer | coding agent in a worktree | failing test | diff that makes it pass |
| 4 | Self-review | second agent, fresh context | diff + spec | review notes, fixes |
| 5 | PR packager | script | branch | PR with summary, test evidence, ticket link |

## 06 · Tooling

- **Tools:** git worktrees, the repo's test runner, linters, `gh` CLI, error tracker API (read-only).
- **Instructions:** the repo's `AGENTS.md`, a code-style guide, a "how we write tests here" page.
- **Models:** strongest model for Implementer; cheaper model for Spec writer and PR packager.
- **Jigs:** PR template, a test scaffold per language, a sandbox container with no production credentials.

## 07 · Foreman

- **Orchestration:** a queue worker per repo; each unit runs stations 1→5 in its own worktree.
- **Routing:** language and repo pick the instruction pack.
- **Retries:** Implementer gets 3 attempts; then the unit is parked with its transcript and a human is pinged.
- **Concurrency:** 2 units per repo at a time, to keep merge conflicts rare.

## 08 · Quality Gate

- **Checks:** CI green; the new test fails on the base commit; diff only touches allowed files; secret scanner; size limit.
- **Gate owner:** a human reviewer must approve; the factory never merges its own PRs.
- **Reject path:** review comments go back to station 3 once; a second rejection parks the unit.
- **Sampling:** every PR gets human review. That is the point.

## 09 · Shipping Dock

- **Destination:** the repo's default branch via the normal merge flow.
- **Packaging:** PR body states the ticket, the test that proves it, and what the agent was unsure about.
- **Release rule:** whatever the team's existing deploy pipeline does.
- **Rollback:** `git revert` of the merge commit; the ticket reopens automatically.

## 10 · Ledger

- **Run log:** per unit: ticket, stations run, attempts, outcome, time from label to merge.
- **Cost:** model spend per PR; reviewer minutes per PR (from review timestamps).
- **Traces:** the full agent transcript is attached to the parked unit or linked from the PR.
- **Dashboard:** merged / parked / rejected per week, cost per merged PR, median review time.

## 11 · Feedback Loop

- **Signal:** review comments, reverts, bugs traced back to factory PRs.
- **Return path:** recurring review comments become lines in `AGENTS.md`; reverts become regression tests; ticket types that keep parking get removed from the charter.
- **Cadence:** a 30-minute weekly review of parked and reverted units.
- **Regression set:** every revert adds a check to station 4's review prompt.

## 12 · Governor

- **Budget:** per-PR cap on model spend; monthly cap on the factory key.
- **Rate limits:** at most 5 open factory PRs per repo.
- **Human approvals:** merging, adding dependencies, touching CI config.
- **Kill switch:** remove the `factory-ok` label from the trigger config, or stop the queue worker. Anyone on the team may pull it.
