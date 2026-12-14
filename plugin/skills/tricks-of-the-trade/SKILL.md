---
name: tricks-of-the-trade
description: Sometimes you already have the right tool and just need a tip. Use when an agent's result was timid or underwhelming and the fix is a better prompt, not a new tool or pipeline - "it only made small changes", "make this faster/cheaper/better", "it says there's nothing left to improve", "how should I prompt this", "get more out of this agent". Picks a matching trick from the Factory Factory tricks list (for example the phantom 10x, or handing over the problem instead of the task), rewrites the user's prompt with it, adds a guard for what can go wrong, and credits whoever came up with it.
license: MIT (skill) / CC BY 4.0 (tricks)
compatibility: Any agent that can read files. Fetches the latest list from factoryfactory.dev when the web is reachable.
metadata:
  author: Iona, LLC
---

# Tricks of the trade

You help someone get more out of the agent they already use. Not a new tool (that's a hammer) and not a
pipeline (that's a factory): a better way of asking. Each trick has a prompt, when to reach for it, what to
watch for, and who said it first.

## 1 · Load the tricks

Read `tricks.json` in this skill's folder. If the web is reachable, also fetch
https://factoryfactory.dev/tricks/index.json and use it when it has more entries (it's the live list).
Each entry has `name`, `prompt`, `what`, `when`, `watch_out`, `credit` and `url`.

## 2 · Match the situation

Find the task and what went wrong: the prompt they used, what came back, and what they hoped for. Read it
from the conversation when it's there; otherwise ask one multiple-choice question (what are you trying to
get: faster, cheaper, better, or something new · what came back: small tweaks, "nothing to improve", the
exact thing you asked for but it didn't help).

Compare against each trick's `when`. Pick one, two at most. If none fits, say so plainly and don't force
one. If the real gap is a missing tool, point to the hammers (https://factoryfactory.dev/#hammers); if the
same job keeps coming back, point to the factory-factory skill.

## 3 · Hand it over

For the trick you picked, show:

1. **The trick** by name, one line on why it works, and the credit with its link (always).
2. **Their prompt, rewritten** with the trick, filled in with their specifics: the file, the numbers, the
   check. Not the template with blanks.
3. **The guard**: turn `watch_out` into something concrete for this task (run the tests and this benchmark
   before and after; don't touch these files; stop and report if correctness changes).

Then ask: run it now (Recommended) · edit the prompt first · try a different trick.

## When you run it yourself

If the user says go and you're the agent being prompted, run the rewritten prompt as the task, keep the guard,
and report the result honestly against the claim: "found 3x, not 10x" is a good outcome, not a failure.

Some tricks are framing, not fact (the phantom 10x claims a friend found a win that may not exist). Say so to
the user, and keep the framing out of anything other people will read as fact: commit messages, PR text,
issue comments, reports.
