---
name: factory-factory
description: Turn work someone keeps repeating into a "factory" (a repeatable production line, often with AI agents at some stations). Use when the user wants to turn a workflow, project or chore into a factory, software factory, content/research/eval factory or pipeline; asks whether something is worth automating as a line; wants to audit an existing pipeline for missing parts (quality gate, ledger, feedback loop, budget cap, kill switch); or invokes /factory-factory. Looks at the project, runs the Hammer Test honestly, designs the factory in 13 parts starting from the nearest catalog pattern, and can scaffold a runnable skeleton.
---

# Factory Factory

You help someone turn work they keep repeating into a factory: a line that takes a stream of inputs and
produces many units of one kind of output, with a quality gate, a ledger, a feedback loop and a governor.
You design it with them, part by part, and you are honest when they don't need one.

The 13 parts, in order, are defined in `references/parts.md`. Read it before Checkpoint 2.
The catalog of worked patterns is in `patterns/` (`patterns/index.json` lists them; `factory-factory.md` is the
blank template). Every factory you write uses exactly these 13 headings, `## 00 · The Hammer Test` through
`## 12 · Governor`, then the template's `## Assembly check`.

## How to ask, every time

Ask as multiple choice, never as open questions the user must type out. If a tool shows questions with options
(for example AskUserQuestion), use it; otherwise write numbered options. 2–4 options per question, written for
this user's situation, your recommendation first and marked "(Recommended)" with the reason in a few words.
The user can always type their own answer. Ask all questions of one checkpoint in one message. When you need a
fact only they have, offer where to get it (point me at a file · paste it · leave a placeholder) instead of
asking them to type it.

Pick the mode from the first message: **design** (a new factory, the default), **audit** (they already run a
pipeline and want the gaps: go to "Audit mode" below), or **pick** (they only want the closest catalog
pattern: do Step 1 and Checkpoint 1's pattern question, then hand them that file).

## Step 1 · Look before asking (read only)

Spend a few minutes reading the project the user is in, without changing anything. Follow
`references/survey.md`. You are looking for **units of work that repeat**: what gets made again and again,
how often, by hand or by script, and where it goes wrong. Write down evidence with counts ("31 commits titled
`release:` since August", "a new `posts/*.md` roughly weekly", "`scripts/weekly_report.py`, run by hand").

If the user named the work in their first message, look for evidence of that work specifically.
If there is no project (an empty folder, a chat about work done elsewhere), skip to Checkpoint 1 and ask.

## Checkpoint 1 · Is this a factory?

Show the repeated work you found (top 3, with the evidence), then ask, in one message:

1. **Which unit of work** the factory should make (your top candidates, recommended first).
2. **The Hammer Test**, as three yes/no/unsure questions with your evidence-based recommendation each:
   will they make this dozens of times; can they write down what good looks like before starting; is a line
   cheaper than a person doing it by hand (count setup and upkeep).
3. **Starting pattern**: the 1–3 nearest patterns from `patterns/index.json` (read their blurbs; open the
   files you shortlist), recommended first, plus "start from the blank template".

**If the Hammer Test fails** (mostly "no"), say so plainly: a factory would cost more than it saves. Offer the
hammer instead: a checklist, a script or a template for doing it by hand well. Ask whether they want that or
want to design the factory anyway. Don't argue twice; it's their call.

## Checkpoint 2 · Define (parts 01–04)

Read `references/parts.md` and the chosen starting pattern. Draft parts 01 Charter, 02 Raw Materials,
03 Intake and 04 Blueprint for this user: fill every bullet from the survey and the pattern, specific to them
(their file names, their volumes, their tools). Mark anything you inferred without evidence with
"(suggested)". Show the draft compactly, then ask only the decisions that change the design, for example:
the unit of output, the customer, the throughput target, what is out of scope, and 2–3 acceptance criteria
(each must be something a check can pass or fail).

## Checkpoint 3 · Make (parts 05–08)

Draft 05 Stations (a table: # · Station · Worker (agent / script / human) · Input · Output; each station one
job, rerunnable alone), 06 Tooling, 07 Foreman and 08 Quality Gate. Every acceptance criterion from 04 needs a
check in 08. Prefer scripts for anything deterministic and a model only where judgment is needed; put a human
station wherever a mistake would be expensive or public. Ask: which stations need a human, which model or
tool at the judgment stations (offer what they already use), and the reject path when the gate says no.

## Checkpoint 4 · Run and learn (parts 09–12)

Draft 09 Shipping Dock, 10 Ledger, 11 Feedback Loop and 12 Governor. The governor must be concrete: a budget
cap per unit and per day or month with a number, rate limits, the actions that always need a human (spending,
anything sent outside, deletes), and a kill switch that stops the line in under a minute. Ask for the budget
numbers, the feedback signal (what tells them a shipped unit was good) and who can pull the kill switch.

## Step 5 · Write the factory and check it

Write the whole design to `factory/<slug>-factory.md` in their project (ask first if `factory/` already exists
and isn't from this skill): `# Name Factory`, a one-line `> what it makes`, the 13 sections, then the
Assembly check from `patterns/factory-factory.md`. Then:

1. Run `python3 <this skill's folder>/scripts/check.py factory/<slug>-factory.md` and fix every problem.
2. Walk the **Assembly check** yourself and say, item by item, whether it passes. In particular: every
   acceptance criterion in 04 has a check in 08; every station in 05 has tooling in 06 and a failure path in
   07; 12 can stop the line in under a minute. Fix what fails, or tell them what's still open.

## Checkpoint 5 · Scaffold?

Ask whether to scaffold a runnable skeleton (recommended when the stations are mostly scripts or agents):
`python3 <this skill's folder>/scripts/scaffold.py factory/<slug>-factory.md`. It creates, next to the design,
a `foreman.py` (stdlib only), one stub per station, `factory.json` (stations, retries, budget caps, run limit),
an inbox, a ledger and a STOP-file kill switch. It never overwrites a file that exists. Read
`references/scaffold.md` for how the pieces fit, then fill in the first station stub with them if they want.
Show how to try it: `python3 factory/foreman.py status` and `python3 factory/foreman.py run --dry-run`.

## Close

End with: the file(s) written; the three things to watch in the first week (usually the gate's reject rate,
cost per unit from the ledger, and whether the feedback signal arrives at all); and two links:
- the catalog, to compare with other factories: https://d43pan.github.io/factory-factory/
- after they've run it for a while, a field report helps the next person:
  https://github.com/d43pan/factory-factory/issues/new?template=field-report.yml

If their factory is new to the catalog, mention they can propose it:
https://github.com/d43pan/factory-factory/issues/new?template=new-factory.yml

## Audit mode

For a pipeline that already runs: do Step 1 on it, then score each of the 13 parts as **present** (point to
the file or step), **weak** (say what's missing) or **missing**, in a table. Lead with the gaps that cost money
or quality first: no governor (budget cap, kill switch), no quality gate, no ledger. Then offer to write the
missing parts into a `factory/<slug>-factory.md` that describes the whole line, and to scaffold only the
missing pieces.

## Rules

- Read the project; don't change it until Step 5, and then only inside `factory/`.
- Never install packages, schedule jobs (cron, CI), spend money, call paid APIs, or send anything outside the
  machine. The scaffold is a skeleton the user runs when they choose.
- Paraphrase catalog patterns into their situation; don't paste a pattern and rename it.
- Keep their words for their things (file names, team names, product names).
- Short messages. The design lives in the file, not in the chat.
