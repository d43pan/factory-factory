# Orphanware Adoption Factory

> Takes the tools still running after their owners left (flows, scripts, agents, sheets, little apps) and gives every one a home: adopted by a named owner, given an expiry date, or retired in a way you can undo.

## 00 · The Hammer Test

- [x] Same kind of thing many times: every leaver, reorg and AI-built side project leaves tools behind, and security vendors count tens of thousands of low-code apps, agents and automations in a large company. Every one needs the same questions answered: what does it do, who depends on it, who owns it now.
- [x] Specifiable: "adopted" can be written down before you start (a named owner who said yes, a co-owner, the code in a repo, a runbook, credentials that aren't one person's) and so can "safely retired".
- [x] Cheaper as a line: finding the owner, reading the flow, tracing its runs and chasing a manager for an answer is slow by hand, and the steps are the same every time.

Not a fit: one known orphan. Adopt it by hand this afternoon (reassign it in the admin center, add a co-owner, write three lines of docs). Also not a fit if nobody can make the final call: without someone allowed to say "retire it", the line just builds a longer list of orphans.

## 01 · Charter

- **Product:** a home for every running tool nobody owns. Each one leaves the line in one of four states: **adopted**, **expiring** (a date is set and someone agreed), **retired** (switched off, archived, restorable) or **replaced** (by something that is owned).
- **Customer:** the organization's platform or IT team and the business teams that depend on the tools. The line is built so an outside team or an agent can be hired to run it: it needs read access to the platforms and a named decision-maker on the client side, and the client keeps every decision.
- **Unit of output:** one adoption dossier per tool, ending in its disposition and signed off by whoever made the call.
- **Throughput target:** sweep everything every week; every tool triaged within 5 working days of being found; risky tools (see 03) adopted or contained within 30 days.
- **Out of scope:** rewriting tools (adopted tools that need real work become tickets for the software factory); deciding business policy; changing anything that moves money without the business owner's written approval.

## 02 · Raw Materials

| Source | What it gives the line |
|--------|------------------------|
| Platform inventories | every flow, app, agent and connection: low-code admin centers (Power Platform inventory and Advisor), Zapier, Make, n8n, Apps Script, Airtable, cloud accounts, schedulers and cron hosts |
| Identity and HR | leavers, movers and their managers; who each service account and connection actually belongs to |
| Run history | when each tool last ran, how often, what it read and wrote, who opened it |
| Code and config | repos, exported flow definitions, scripts, CODEOWNERS files, the software catalog |
| Lineage | which tables, files and reports each tool feeds (OpenLineage or the warehouse's own lineage) |
| People | the leaver's manager, the team that uses it, anyone who complained last time it broke |

- **Format:** one inventory row per tool, merged across platforms, with the raw definition and the last 90 days of run history attached.
- **Volume:** hundreds to tens of thousands of tools; dozens of new orphans a month in a large company.
- **Provenance:** read-only access first, always. Don't trust a single owner column: some inventories show the creator and never update when ownership changes. Confirm against identity data.

## 03 · Intake

- **Triggers:** a leaver or mover event; a platform signal ("no valid owner", "unused for 60 days", a CODEOWNERS entry that points at nobody); a break incident; and a full lifecycle review every six months.
- **Work order fields:** tool, platform, last known owner, their manager, last run, runs per month, users, downstream consumers, credentials it uses and whose they are, data it touches, suspected risk tier.
- **Triage by business risk and value, not by who built it or whether AI wrote it:**
  - **Tier 0, personal:** one person's script or sheet. Default outcome: an expiry date, or delete.
  - **Tier 1, shared:** a team uses it. Needs a named owner, a co-owner, a repo and basic docs.
  - **Tier 2, the business runs on it:** money, payroll, customer data, anything regulated or feeding a report people act on. Needs full change control, tests and a restore plan, and is contained (credentials rotated to a service account, a backup taken) before anything else.
- **Queue:** tier 2 first, then by runs per month × number of downstream consumers. Tools that haven't run in 90 days go to the retirement path by default.

## 04 · Blueprint

- **Spec format, the adoption dossier:** *What it does → Evidence → Who depends on it → What it touches → Whose credentials → Risk tier → Disposition → Owner, co-owner → Check date.*
- **Acceptance criteria:**
  - every statement about what the tool does cites a source line, a flow step or a run log; nothing is described only from a summary;
  - tier 1 and up has characterization tests or recorded sample runs that pin down today's behaviour, bugs included, before anyone changes it;
  - credentials are moved to a service account or the new owner's, never copied;
  - the new owner accepted in writing, and has a co-owner;
  - a retired tool has an archived copy, a restore procedure and a date after which it's deleted.
- **Example:** *"Final_v3_USE THIS ONE"*, a Power Automate flow built in 2023 by a VP who left. Evidence: runs every payday, reads the HR export, writes adjustments to the payroll staging table (flow steps 4–9; 26 runs in 90 days). Depends on it: Finance, payroll provider import. Whose credentials: the VP's disabled account, kept alive by a licence exception. Tier 2. Disposition: adopted by the payroll systems lead, co-owner in Finance ops; connection moved to a service account; characterization runs recorded for three pay periods; ticket opened to replace it properly. Check date: next quarter.
- **Anti-examples:** "adopted by IT" (no person); an AI-written description with no citations; a scream test as the only way of finding out who uses something; deleting on day one.

## 05 · Stations

| # | Station | Worker | Input | Output |
|---|---------|--------|-------|--------|
| 1 | Sweep | scripts | platform inventories, identity data | merged inventory; new orphans flagged |
| 2 | Find the people | agent | orphan + identity, git and run data | last owner, their manager, likely adopters, with the evidence for each |
| 3 | Triage | agent + rules | work order | risk tier, queue position, default disposition |
| 4 | Ask, with a timer | agent drafts, human sends | triaged orphan | a notice to the manager and users, with a reply-by date |
| 5 | Characterize | agent, human reviews | definition, code, 90 days of runs, lineage | what it actually does, cited; characterization tests or recorded runs |
| 6 | Dossier writer | agent | everything above | the adoption dossier |
| 7 | Hand over | human, agent helps | dossier + a yes | ownership and co-owner set, credentials rewired, catalog entry with a required owner, runbook |
| 8 | Retire | agent, human approves | dossier with no adopter or a "retire" call | staged shutdown: notify, disable, archive, delete after the restore window |
| 9 | Prevent | agent | patterns across dossiers | proposed rules: leaver checklist item, required co-owner, default expiry dates |

The ask-with-a-timer step borrows from the open-source distributions, which have adopted orphaned packages for decades: tell the owner (here, their manager) in writing, give a fixed window to object or claim it, then hand it over. Debian gives 21 days to object before salvaging a package; PyPI makes three contact attempts and stops waiting after six weeks.

## 06 · Tooling

- **Tools:** read-only APIs for each platform's inventory and run history; scoped write access only for reassigning, disabling and exporting; the identity system's leaver feed; the software catalog (an owner field that can't be left empty); a lineage tool; a test harness that can replay a flow on recorded inputs.
- **Instructions:** the three risk tiers with examples from this organization; notice templates for managers and users; the retirement runbook; the client's list of systems that need the business owner's sign-off.
- **Models:** a small model for sweep summaries and notices; a stronger model for characterization, which must cite the line or run behind every claim.
- **Jigs:** the dossier template; the work-order schema; the retirement checklist (notify → disable → archive → wait → delete).

## 07 · Foreman

- **Orchestration:** a weekly sweep feeds triage; each orphan then moves through ask → characterize → dossier → hand over or retire, as a state machine with dates.
- **Routing:** tier 2 goes straight to containment and a named human; anything that needs rewriting becomes a ticket for the software factory; anything with no reachable manager goes to the client's platform admin.
- **Retries:** a notice with no reply is resent once, then escalated one level up; silence never counts as permission to delete, only to disable after the window.
- **Concurrency:** characterization runs in parallel; at most a few disables per platform per day, so anything that breaks can be traced to one change.

## 08 · Quality Gate

- **Checks:** every claim in a dossier has a citation; tier 1 and up has tests or recorded runs; credentials moved, not copied; the owner's acceptance is on file; a retired tool's archive restores in a test before the original is deleted.
- **Gate owner:** the adopting owner signs their dossier; the client's decision-maker signs every tier 2 dossier and every retirement.
- **Reject path:** a dossier that fails goes back to characterize with the failing check named.
- **Sampling:** a person checks one AI-written description a week against the tool's actual runs. Studies of model-written code documentation find roughly one in five descriptions wrong in some way, so this sampling is the gate, not an extra.

## 09 · Shipping Dock

- **Destination:** the software catalog entry, the repo holding the exported definition and tests, the runbook, and a notice to the people who use it.
- **Packaging:** the dossier links to the catalog entry, the repo and the decision record.
- **Release rule:** ownership changes and expiry dates go out when the gate passes; disables go out after the reply-by date; deletes only after the restore window.
- **Rollback:** re-enable from the archive with the recorded restore procedure; the ledger marks the tool "restored" and why, which becomes a triage lesson.

## 10 · Ledger

- **Run log:** every tool's state and the date it entered it (found, triaged, asked, characterized, adopted, expiring, retired, restored).
- **Cost:** model spend per dossier; human minutes per dossier; licence and hosting cost of the tools retired.
- **Traces:** the evidence behind every dossier claim, the notices sent and the replies.
- **Dashboard:** orphans by tier and age, time to a home, adoptions vs retirements, restores after retirement. Watch the oldest orphan: Debian's longest-orphaned package waited about twenty years. Without a retirement deadline, this number only grows.

## 11 · Feedback Loop

- **Signal:** restores after retirement (triage got the tier wrong); tools that become orphans again (adoption didn't stick); predicted adopters who said no.
- **Return path:** restores change the triage rules (03); re-orphans tighten the handover checklist (07) and feed the prevent station's rules (05); wrong predictions improve how station 2 picks adopters.
- **Cadence:** monthly review across all dossiers; the six-monthly lifecycle review re-checks every adopted tool still has a live owner.
- **Regression set:** every restore and every tier 2 incident becomes a case station 3 must triage correctly next time.

## 12 · Governor

- **Budget:** monthly cap on model spend and on human review hours; when it's near, sweep and triage continue but characterization runs for tier 2 only.
- **Rate limits:** a cap on disables per platform per day; no more than one notice per manager per week, batched.
- **Human approvals:** every disable of a tier 1 or tier 2 tool; every delete; every credential change; anything touching money, payroll or customer data; anything that contacts people outside the client.
- **Kill switch:** one switch stops all disables and notices and re-enables anything disabled in the last 24 hours; the client's decision-maker and the line's operator can both pull it.

---

## Assembly check

A factory is ready to switch on when:

- [ ] 00 says yes, you need a factory, and someone has the authority to say "retire it".
- [ ] Every acceptance criterion in 04 has a check in 08.
- [ ] Every station in 05 has its tooling in 06 and a failure path in 07.
- [ ] 10 records enough to explain any dossier that 08 rejected and any restore after retirement.
- [ ] 11 points at a specific part it will change.
- [ ] 12 can stop the line in under a minute.

## Sources

Inspired by [Joe Reis, "The Coming Orphanware Epidemic"](https://joereis.substack.com/p/the-coming-orphanware-epidemic) (2026), which names orphanware and proposes triage by business risk and value; and [Sam Panini's post](https://www.linkedin.com/posts/spanini_the-coming-orphanware-epidemic-activity-7537944146771320832-kjYm) with the "Final_v3_USE THIS ONE" flow and the missing adoption agency. This pattern paraphrases both; read them for the authors' own words.

Practices borrowed from:

- Open-source adoption: [Debian's orphaning and salvaging process](https://www.debian.org/doc/manuals/developers-reference/pkgs.en.html), [PEP 541](https://peps.python.org/pep-0541/), the [Apache Attic](https://attic.apache.org/) and [CNCF archiving](https://contribute.cncf.io/projects/lifecycle/archiving) (retire to somewhere you can revive from).
- Low-code governance: Microsoft's [CoE Starter Kit governance components](https://learn.microsoft.com/en-us/power-platform/guidance/coe/governance-components) (orphans routed to the leaver's manager, inactivity and retirement windows) and [managing a flow whose owner left](https://learn.microsoft.com/en-us/troubleshoot/power-platform/power-automate/flow-management/manage-orphan-flow-when-owner-leaves-org); [Entra agent sponsors](https://learn.microsoft.com/en-us/entra/agent-id/agent-owners-sponsors-managers) for AI agents.
- Ownership: [Backstage's required owner](https://backstage.io/docs/features/software-catalog/descriptor-format).
- Understanding before changing: [characterization tests](https://en.wikipedia.org/wiki/Characterization_test) (Michael Feathers), [the strangler fig](https://martinfowler.com/bliki/StranglerFigApplication.html) (Martin Fowler), [OpenLineage](https://github.com/OpenLineage/OpenLineage).
- Why not a scream test: [Microsoft's move to lifecycle management](https://www.microsoft.com/insidetrack/blog/moving-from-a-scream-test-to-holistic-lifecycle-management-how-we-manage-our-azure-services-at-microsoft/).
- Why AI descriptions need a gate: [a study of model-written code comments](https://arxiv.org/html/2406.14836v1).
