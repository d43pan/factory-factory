# Survey: finding the work that repeats

Read only. The goal is evidence, with counts, of units of work that get made again and again.
Spend a few minutes, not an hour; stop when you have 3 good candidates.

## Where to look

| Look at | What it tells you |
|---|---|
| `README*`, `docs/`, `AGENTS.md`, `CLAUDE.md` | what the project makes and for whom; any described process |
| `git log --since="6 months ago" --pretty=%s` | repeated commit prefixes or phrases (`release:`, `weekly`, `post:`, `bump`, `fix typo in`) and how often |
| `git log --since="6 months ago" --name-only --pretty=format: \| sort \| uniq -c \| sort -rn \| head -30` | files and folders touched again and again |
| folders of many similar files (`posts/`, `reports/`, `episodes/`, `migrations/`, `evals/`) | a unit of output that already exists, and its cadence (file dates) |
| `scripts/`, `bin/`, `Makefile`, `package.json` scripts, `justfile` | work already half-automated, often run by hand |
| `.github/workflows/`, other CI files | what already runs on a schedule or on every change (stations that exist) |
| issue and PR templates, `CHANGELOG` | intake forms and release rhythm |
| prompts or agent configs (`prompts/`, `*.prompt.md`, `.claude/`) | where a model already does work |

Don't read secrets (`.env`, credential files), and don't run the project's code.

## What to write down

For each candidate unit of work:
- **Unit:** what one finished item is ("one release note", "one triaged issue", "one client report").
- **Cadence and volume:** how often, how many, with the evidence ("~1/week, 27 files in `reports/` since June").
- **How it's made today:** by hand, by script, partly by an agent; which steps exist.
- **Where it goes wrong:** reverts, "fix" commits right after, TODOs, issues about it.
- **What already exists:** scripts, CI jobs or prompts that could become stations.

Rank candidates by volume × pain × how specifiable the output is. High volume of a thing nobody can define
is not a factory yet; say so.
