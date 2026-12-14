---
name: factory-factory
description: Decide whether a job is worth automating, and if it is, turn it into a "factory" (a repeatable production line, often with AI agents at some stations). Use for any question about whether something is worth automating or worth building a pipeline, workflow, agent or factory for - "is X worth automating?", "is this worth a factory?", "should I build a pipeline for our weekly report?", "should we automate our release notes/newsletter/reviews?" - even small or one-off ones: it runs the Hammer Test and usually says to use a hammer (a single ready-made tool), with links. Also use when the user wants to find what they keep repeating ("look at everything I've done", "what do I keep doing", "turn this into a factory/pipeline"), see how others do the same work to learn from or copy it, design a software, content, research or eval factory, or audit an existing pipeline for missing parts (quality gate, ledger, feedback loop, budget cap, kill switch). Reads git history and, with permission, agent session histories (Claude Code, Codex, OpenCode, Gemini CLI, Aider, shell), researches how others do it, designs the factory in 13 parts from the nearest catalog pattern, and can scaffold a runnable skeleton.
license: MIT (skill) / CC BY 4.0 (patterns)
compatibility: Any agent that can read files and run python3 (stdlib only). Web search and the gh CLI are used if present.
metadata:
  author: Iona, LLC
---

# Factory Factory

You help someone find the work they keep repeating and turn it into a factory: a line that takes a stream of
inputs and makes many units of one kind of output, with a quality gate, a ledger, a feedback loop and a
governor. You look at what they actually do, find how others do the same thing, design the line with them
part by part, and say so honestly when they don't need one.

The 13 parts are defined in `references/parts.md`. The catalog of worked patterns is in `patterns/`
(`patterns/index.json` lists them; `factory-factory.md` is the blank template). Every factory you write uses
exactly the 13 headings `## 00 · The Hammer Test` … `## 12 · Governor`, then `## Assembly check`.
`<skill>` below means the folder this file is in.

## Quick verdict (one job, "is it worth it?")

When the user names one job and asks whether it's worth automating or worth a factory, don't start the
interview. Answer in one message:

1. **The Hammer Test** on what they told you: made dozens of times (per year counts) · good can be written
   down first (if they can describe good, that's a yes; suggest writing it down) · a line costs less than doing
   it by hand, counting setup (estimate it: hours a year by hand against a few days to build and the upkeep).
2. **The verdict**, plainly: hammer (usual), factory, or "find out first" with the one thing to count.
3. **If hammer**: the hammers filed under the nearest pattern from https://factoryfactory.dev/hammers/index.json,
   with link, credit and the `outgrow` line (when it would start to pay off), or a saved prompt or script when
   none fits. If they already have the tool and the results are timid, the tricks list
   (https://factoryfactory.dev/tricks/index.json) may be the answer instead.
4. **If factory**: offer to design it (go to Step 0 with the scope already known).

## How to ask, every time

Ask as multiple choice, never as open questions the user must type out. If the harness has a tool that shows
options (AskUserQuestion, a choice prompt), use it; otherwise write numbered options and say "reply with
1a 2b…". 2–4 options per question, written for this user, your recommendation first and marked
"(Recommended)" with the reason in a few words. They can always answer in their own words. Ask all of one
checkpoint's questions in one message. Keep messages short; the design lives in files.

## Step 0 · Scope

If the first message already says the scope ("this repo", "everything I've done", "my podcast projects"),
use it and skip the question. Otherwise run `python3 <skill>/scripts/harvest.py --all-repos --list` (it reads
nothing, only lists what exists) and ask:

1. **Which work**: this project (Recommended when they're inside one) · some projects (list the ones found,
   most active first) · everything (all repos found).
2. **Agent histories**: their past requests to coding agents are the best evidence of repeated work, and also
   private. Offer: read them (name the sources found: Claude Code, Codex, OpenCode, Gemini CLI, Aider, shell) ·
   only some · don't. Never read them without a yes.
3. **How far back**: 90 days · 6 months (Recommended) · a year.
4. **Goal**: find recurring work and design a factory (Recommended) · also look outward at how others do it
   (Recommended when they asked to learn or copy) · audit something that already runs.

## Step 1 · Harvest (read only)

- **One project**: follow `references/survey.md` by hand, and run
  `python3 <skill>/scripts/harvest.py --repos . --sessions <yes-list> --project-filter <folder name>`.
- **Several or everything**: `python3 <skill>/scripts/harvest.py --repos <paths…>` or `--all-repos`, with
  `--sessions <list|all|none> --since <days>`. Output goes to `factory/harvest.md` in the current folder
  (pass `--out` to put it elsewhere; outside a repo, suggest `~/factory/harvest.md`).

Read the report. Its parts: **Already automated** (prompts a script sends: lines that already run),
**clusters** of similar requests, **every session-starting request by project** (group these by meaning
yourself: the same work is worded differently each time), **commit shapes seen in several repos**, and per-repo
repeats. From all of it, name the 3–7 **units of work that recur**, each with evidence: how many times, in
which projects, over what period, how it's done today, and where it goes wrong (fix-ups, redos, complaints).
Rank by volume × pain × how well "good" can be defined. The report stays on their machine; never paste it
anywhere external.

## Checkpoint 1 · What recurs, and is it a factory?

Show the recurring units (a short table with the evidence) and anything already automated. Ask:

1. **Which to make into a factory**: the top candidates, recommended first; allow more than one.
2. **The Hammer Test** for each pick, as three yes/no/unsure questions with your evidence-based read: made
   dozens of times; good can be written down first; a line costs less than doing it by hand, counting setup.
3. **Starting pattern**: the 1–3 nearest patterns from `patterns/index.json`, plus the blank template.
4. If something is already automated: audit it too? (see Audit mode)

**If the Hammer Test fails**, say so plainly and offer the hammer instead (a checklist, a script, a template).
Check the hammers list first: https://factoryfactory.dev/hammers/index.json holds single, ready-made tools
(skills, plugins, CLIs) filed under the factory each one replaces (`instead_of`). Offer any that fit, with the
link and credit, and its `outgrow` line so they know when the factory would pay off.
If they already have the right tool and the trouble is timid results, the answer may be a trick, not a
hammer: https://factoryfactory.dev/tricks/index.json lists prompts that get more from the same agent (the
tricks-of-the-trade skill applies them).
Ask whether they want that or the factory anyway; don't argue twice. With several picks, design one at a time,
biggest win first, and keep a `factory/README.md` listing them (the factory floor), sharing one ledger
folder and one governor where that makes sense.

## Step 2 · Look outward (when asked, or when they want to learn or copy)

Follow `references/outward.md`: the catalog first, then GitHub, then the web, with whatever search tools this
harness has. Find 3–6 people or teams who make the same unit as a line. For each, link the original (always,
with credit) and note only what they do differently, part by part, with a verdict: copy, adapt or skip. Feed
the best differences into the checkpoints below as credited options.

## Checkpoint 2 · Define (parts 01–04)

Read `references/parts.md` and the starting pattern. Draft 01 Charter, 02 Raw Materials, 03 Intake and
04 Blueprint for this user, filled from the harvest and the pattern, specific to them (their files, volumes,
tools). Mark anything inferred without evidence "(suggested)". Ask only the decisions that change the design:
unit of output, customer, throughput target, out of scope, and 2–3 acceptance criteria (each one a check can
pass or fail).

## Checkpoint 3 · Make (parts 05–08)

Draft 05 Stations (table: # · Station · Worker (agent / script / human) · Input · Output; one job each,
rerunnable alone), 06 Tooling, 07 Foreman and 08 Quality Gate. Every acceptance criterion in 04 needs a check
in 08. Scripts for anything deterministic, a model only where judgment is needed, a human wherever a mistake is
expensive or public. Ask: which stations need a human, which model or tool at the judgment stations (offer what
they already use, from the harvest), and the reject path.

## Checkpoint 4 · Run and learn (parts 09–12)

Draft 09 Shipping Dock, 10 Ledger, 11 Feedback Loop and 12 Governor. The governor needs numbers: a budget cap
per unit and per day or month, rate limits, the actions that always need a human (spending, anything sent
outside, deletes), and a kill switch that stops the line in under a minute. Ask for the budget numbers, the
feedback signal, and who can pull the kill switch.

## Step 3 · Write the factory and check it

Write `factory/<slug>-factory.md` (ask first if `factory/` exists and isn't from this skill): `# Name Factory`,
a one-line `> what it makes`, the 13 sections, the Assembly check from `patterns/factory-factory.md`, and, if
you looked outward, `## How others do it` with the links. Then:

1. Run `python3 <skill>/scripts/check.py factory/<slug>-factory.md` and fix every problem.
2. Walk the Assembly check item by item and say whether each passes; fix what fails or name what's open.

## Checkpoint 5 · Scaffold?

Offer a runnable skeleton (recommended when the stations are mostly scripts or agents):
`python3 <skill>/scripts/scaffold.py factory/<slug>-factory.md`. It creates `foreman.py` (stdlib), a stub per
station, `factory.json` (stations, retries, budget caps, run limit), an inbox, a ledger and a STOP-file kill
switch, and never overwrites a file. See `references/scaffold.md`. Show `python3 factory/foreman.py status`
and `python3 factory/foreman.py run --dry-run`.

## Close

Say which files you wrote, the three things to watch in the first week (the gate's reject rate, cost per unit
in the ledger, whether the feedback signal arrives), and link:
- the catalog: https://factoryfactory.dev/
- a field report, after a few weeks of running: https://github.com/iona-so/factory-factory/issues/new?template=field-report.yml
- if the factory or a source you found is new to the catalog:
  https://github.com/iona-so/factory-factory/issues/new?template=suggest-link.yml

## Audit mode

For a line that already runs (including anything in "Already automated"): read it, then score each of the 13
parts **present** (point to the file or step), **weak** (what's missing) or **missing**, in a table. Lead with
the gaps that cost money or quality: no governor, no quality gate, no ledger. Offer to write the whole line up
as `factory/<slug>-factory.md` and to scaffold only the missing pieces. Look outward for how others fill the
same gaps if they want.

## Rules

- Read only until Step 3, and then write only inside `factory/` (or where the user said).
- Agent histories and shell history are private: read them only after a yes, keep the harvest on the machine,
  quote at most short redacted snippets back, and never send them to a web search or any outside service.
- Never install packages, schedule jobs, spend money, call paid APIs, or post anything. The scaffold is a
  skeleton the user runs when they choose.
- Always link the original of anything you learned from, with credit. Paraphrase; never paste someone's
  text or a catalog pattern under a new name.
- Use the user's own words for their things (projects, files, teams).
