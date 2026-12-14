# Company Factory

> Turns a goal into a small staff of agents: an org chart where every role names its job, its cost and the one number it moves, hired only with approval, reviewed every week, and let go when its number doesn't move.

## 00 · The Hammer Test

- [x] Same kind of thing many times: every product past "it works" needs the same functions (growth, analytics, revenue, design, support), and every new product or bet needs them staffed again.
- [x] Specifiable: a role can be written down before it exists. Its job, the number it moves, what it may do alone, what it must ask for, and what it costs a month.
- [x] Cheaper as a line: the org chart, the role brief, the budget line and the weekly review are the same work for every role; only the goal and the number change.

Not a fit: a one-off task (give it to one agent, don't hire a department); a product with no number to move yet (build it first); functions whose output is mostly sends to people, unless a human approves every send; anything where you can't say in one sentence what the role is for.

## 01 · Charter

- **Product:** a staffed, governed team of agent roles working toward one goal, plus a weekly report on what each role moved.
- **Customer:** the owner who sets the goal; through them, the product's users.
- **Unit of output:** one hire: a role brief, its budget line, its approval, its first week of work, and its first review. Later units are reviews, re-scopes and firings.
- **Throughput target:** a proposed org chart within an hour of the goal; a role working the same day it's approved; one review per role per week (suggested).
- **Out of scope:** hiring people; spending money beyond the roles' model budgets; any role that signs, pays, posts or messages people without a human; changing the goal itself.

## 02 · Raw Materials

- **Sources:** the goal in the owner's words; the product's charter, metrics and kill signals; what already exists (other factories, existing roles, scripts); the tools and credentials that could be granted; each role's past reviews.
- **Format:** a one-paragraph goal; a metrics snapshot with dates; a list of available tools with their scope (read-only or write).
- **Volume:** one goal; 2–6 roles at a time (suggested). More than that and the review won't fit on one screen.
- **Provenance:** every number a role claims to have moved comes from a source the role can't write to.

## 03 · Intake

- **Trigger:** the owner states a goal ("build a company around this app"), or a weekly review shows a number nobody owns.
- **Work order fields:** the goal; the number that says it's met; the deadline; the monthly budget; what the owner will and won't do by hand.
- **Triage:** if an existing role or factory can own the number, extend it instead of hiring; if the work is a one-off, route it to a single agent; only a recurring job with its own number becomes a role.
- **Queue:** one proposal per goal at a time; hires go in order of the number each moves, most important first.

## 04 · Blueprint

- **Spec format:** `org.md` (the goal and one row per role: job, number, cost per month, reports to); one `roles/<name>.md` per role (job in one sentence, the number and where it's read, may-do-alone list, must-ask list, tools and their scope, budget, review day); `ledger.md`.
- **Acceptance criteria:** (a) every role moves exactly one number, and no two roles own the same one; (b) every role's may-do-alone list contains nothing that sends, spends or publishes; (c) every role has a budget, and the sum fits the goal's budget; (d) every tool a role gets is the narrowest scope that does the job, read-only unless the job needs write; (e) every role has a review day and a firing rule (for example: no movement in 3 reviews); (f) the org chart is the smallest one that can reach the goal.
- **Examples:** a growth role whose number is "buyer conversations booked", which may research and draft outreach alone and must ask before any send; an analytics role whose number is "weekly report delivered on time with sourced figures", which reads the database read-only.
- **Anti-examples:** a "CMO" with no number; five roles hired on day one before any has shown it can move anything; a revenue role that adds sponsor cards and affiliate links on its own because nobody said the product isn't for money yet; a role that marks its own homework.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Goal | human, agent asks questions | the owner's goal | the work order, with the number and the budget |
| 2 | Org design | agent (the "CEO") | work order + what exists | `org.md`: proposed roles, smallest first |
| 3 | Role briefs | agent | `org.md` | one `roles/<name>.md` per proposed role |
| 4 | Approve | human (owner) | org chart + briefs | approved, cut or re-scoped, per role |
| 5 | Provision | script + human for credentials | approved briefs | the role's prompt, tools, scoped credentials and budget wired up |
| 6 | Work | the role's agent | its brief + its inbox | done work, and drafts waiting for approval |
| 7 | Unblock | human, once | a blocker a role can't pass (an account, a console, a login) | the blocker removed for every role, for good, written down |
| 8 | Review | agent + script | each role's work + its number from the source | one line per role: moved / flat / worse, cost, next step |
| 9 | Re-org | agent proposes, human approves | reviews | keep, re-scope, merge or fire, per role; new hires for unowned numbers |

## 06 · Tooling

- **Tools:** an agent runtime that can run a named role with its own prompt, tools and spend cap; a secrets broker that hands out scoped, read-only credentials by default; a message channel per role (inbox for asks, outbox for drafts); a metrics source each role reads but can't write.
- **Instructions:** the org-design prompt ("propose the smallest team that can reach the goal; every role moves one number"); the role-brief template; a standing rule that every role asks before it sends, spends or publishes.
- **Models:** a strong model for org design and reviews; the cheapest model that does the job for each role, named in its brief.
- **Jigs:** the `org.md` table; the role-brief template; the review line format; the unblock log (each blocker, how it was removed, which roles it unblocked).

## 07 · Foreman

- **Orchestration:** goal → org design → briefs → approval → provision; then each role runs on its own schedule, and the review runs weekly over all of them.
- **Routing:** asks go up to the CEO agent, which answers what it can and sends the rest to the owner as one batched list; drafts go to the owner for approval; a blocker goes to station 7.
- **Retries:** a role that fails its task twice reports the failure in its review instead of retrying forever; a blocker seen twice gets fixed at station 7, not worked around.
- **Concurrency:** roles run in parallel; at most one new hire per week per goal (suggested), so each hire's effect can be seen.

## 08 · Quality Gate

- **Checks:** (a) a script checks that no two roles own the same number and every role has one; (b) a script checks each may-do-alone list against a deny list (send, post, pay, sign, delete, publish); (c) a script sums the budgets against the goal's cap; (d) the provision step refuses a write credential the brief doesn't justify in a line; (e) every role has a review day and firing rule in its brief; (f) the owner reads the whole org chart before any hire.
- **Gate owner:** the owner approves every hire, every re-scope that widens what a role may do, and every send.
- **Reject path:** a cut role is recorded with the reason; a re-scoped role goes back through (a)–(e).
- **Sampling:** the owner reads one piece of each role's work each week, not just its review line.

## 09 · Shipping Dock

- **Destination:** each role's output goes where the work lives: code to the repo through the software factory, drafts to the owner's approval queue, reports to wherever the owner reads.
- **Packaging:** every piece of work names the role, the number it was meant to move, and its cost.
- **Release rule:** internal work (research, analysis, drafts, code behind CI) ships on the role's own; anything external waits for the owner.
- **Rollback:** fire the role (revoke its credentials, stop its schedule) and keep its notes; revert anything it shipped.

## 10 · Ledger

- **Run log:** per role: hired date, brief version, tasks done, asks raised, drafts approved and cut, blockers hit.
- **Cost:** model spend per role per week against its budget; the owner's minutes per week.
- **Traces:** every review line, with the number and its source, so a firing can be explained.
- **Dashboard:** one screen: each role, its number this week and last, its cost, and its status (working, blocked, on notice).

## 11 · Feedback Loop

- **Signal:** which roles moved their numbers; which kinds of ask the owner always approves; which blockers recur across goals.
- **Return path:** asks the owner always approves become may-do-alone items in the brief template (02→04); roles that never move anything leave the org-design prompt's defaults (06); every unblock is added to the setup checklist for the next goal, so the next company starts past it (05, station 7).
- **Cadence:** weekly per role; monthly across all goals.
- **Regression set:** past org charts and the reviews that led to each firing.

## 12 · Governor

- **Budget:** a monthly cap per role and per goal; a role that hits its cap stops until the next review; real money (ads, purchases, domains) is never in a role's budget.
- **Rate limits:** one new hire per week per goal; a cap on asks per role per day, so the owner isn't flooded.
- **Human approvals:** every hire; any widening of a role's scope; every send, post, payment, signup or public statement.
- **Kill switch:** one file lists the active roles; emptying it stops every schedule and revokes every role credential.

---

## Assembly check

A factory is ready to switch on when:

- [x] 00 says yes, you need a factory.
- [x] Every acceptance criterion in 04 has a check in 08.
- [x] Every station in 05 has its tooling in 06 and a failure path in 07.
- [x] 10 records enough to explain any unit that 08 rejected.
- [x] 11 points at a specific part it will change.
- [x] 12 can stop the line in under a minute.

## Sources

- [This Week in Startups clip (TikTok, @startups, 2026-12-13)](https://www.tiktok.com/@startups/video/7718903552357321997): Jason Calacanis builds a topic-first podcast app with his bot, then asks it "how should I use you to build a company around this?" It proposes a CEO, a design agent, a growth agent and an analytics and revenue agent. He finds where they get stuck (Xcode, TestFlight, a domain registrar), removes each block once, and it stays removed. Stations 2, 6 and 7. His revenue agent proposing affiliate links and sponsor cards before he told it the product isn't for money yet is the anti-example in 04 and the reason for the deny list in 08.
- The author's own setup: a CEO agent over one general-manager agent per product, each GM proposing its own narrow hires with their cost and the number each moves, approved before hiring, nothing sent without the owner. Stations 2–4, the budget rules in 12.

## How others do it

| Source | What they make | Worth copying | Part |
|---|---|---|---|
| [MetaGPT](https://github.com/FoundationAgents/MetaGPT) | a software company of role agents (product manager, architect, engineer) from one line of requirements | roles defined by standard operating procedures, each with fixed inputs and outputs | 04, 05 |
| [ChatDev](https://github.com/OpenBMB/ChatDev) | a virtual software company of chatting role agents | roles that hand work to each other in fixed phases | 05, 07 |
| [CrewAI](https://github.com/crewAIInc/crewAI) | crews of agents, each with a role, goal and tools | role + goal + tools as the unit of a hire | 04, 06 |
| This Week in Startups clip | a bot that staffs a company from a goal | let the CEO agent propose the team; remove each blocker once, for every role | 05 |

**MetaGPT and ChatDev**: copy the idea that a role is defined by what it takes in and what it hands on. Skip the fixed software-company org chart: the roles here come from the goal's number, not a template.

**CrewAI**: copy role + goal + tools as the shape of a role brief. Add what it leaves to you: a number, a budget, a may-do-alone list and a firing rule.

**The clip**: copy the CEO agent proposing the team and the "find where it breaks, fix it once" loop. Add the approval gate before each hire and each send.
