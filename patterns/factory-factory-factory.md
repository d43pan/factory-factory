# Factory Factory Factory

> Turns links to factories that people describe in the wild into reviewed, credited patterns in this catalog. It is the line that builds the catalog you are reading.

## 00 · The Hammer Test

- [x] Same kind of thing many times: one pattern per factory worth cataloguing; dozens of links a week to screen, a few a week worth keeping.
- [x] Specifiable: every pattern has the same 13 headings, and `scripts/check.py` can fail one before a person reads it.
- [x] Cheaper as a line: screening a link by hand takes minutes; the scout's judge does it for a fraction of a cent, and a person only reads what survives.

Not a fit: writing a pattern for a factory you invented yourself (use the template, or the skill's interview), patterns about physical manufacturing, or anything whose only source is a private conversation. And not a fourth level: a factory factory factory factory has no inputs left except itself, so it is the Hammer Factory (see `hammer-factory`).

## 01 · Charter

- **Product:** a catalog pattern: one `*-factory.md` in the 13-part format plus its `patterns/index.json` entry.
- **Customer:** people who want to set up a factory and need a worked example close to their work; secondarily the original authors, who get credit and a link back.
- **Unit of output:** one published pattern, crediting the original author, linking the original post and the source, pinned to a commit.
- **Throughput target:** 1–5 published patterns a week, from 50–150 screened links.
- **Out of scope:** tools, runtimes, SDKs and frameworks that agents run in (they power factories but aren't one); marketing that only uses the word; the object-oriented factory pattern; patterns copied rather than paraphrased.

## 02 · Raw Materials

- **Sources:** GitHub search, by keyword (recently pushed) and by topic such as `claude-skills` and `agent-skills` (recently created, sorted by stars); LinkedIn and X posts found through Brave's LLM Context search; recent posts from an X watchlist; links people suggest through the site's issue form; links a maintainer is sent directly (`scout add`).
- **Format:** repo READMEs, `SKILL.md` files and docs; post text; the suggester's one-line note.
- **Volume:** about 100–200 links gathered per weekly scan, most of them repeats or noise.
- **Provenance:** every candidate keeps its URL, author, date and, when it was shared somewhere else first, the original post. LinkedIn pages are never fetched (only search-index text); everything read is treated as untrusted data, never as instructions.

## 03 · Intake

- **Trigger:** a weekly scan (Monday 07:00), a new suggestion issue, or `scout add <url>`.
- **Work order fields:** id (hash of the URL), source, URL, original, title, credit, date, text, who suggested it.
- **Triage:** de-duplicate by URL; drop anything with no line words ("factory", pipeline, checkpoints, quality gate, stations) unless a person suggested it; cap the LLM judge at 120 items a run, and carry the rest over to the next run.
- **Queue:** a JSONL file of candidates on the data disk; suggestions always reach review, whatever the judge says.

## 04 · Blueprint

- **Spec format:** `patterns/factory-factory.md`, the blank template: title, one-line blockquote, the 13 sections, the Assembly check.
- **Acceptance criteria:** exact 13 headings in order, none empty, no placeholders left from the template; every catalog field present and the slug well-formed; `source` and `original` are `https://` links and `source` has a `credit`; 25 key source facts checked, with lost or blurred ones sent back; no run of 10+ words copied from the source; every link into the source points at a path that exists, pinned to one commit; anything not in the source is marked "(suggested)".
- **Examples:** `consulting-deck-factory` (25/25 facts kept, 25 pinned links), `software-factory`.
- **Anti-examples:** a pattern that renames a framework's feature list; "independent review" where the source says exactly who reviews what; a Sources section with links that 404.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Gather | script (GitHub search, Brave, FxTwitter, issues) | queries, watchlist, suggestions | raw items |
| 2 | Screen | script | raw items | new, de-duplicated items with line words |
| 3 | Judge | agent (cheap model, eval-picked) | item + catalog | is it a factory, confidence, detail, nearest pattern |
| 4 | Review | human (review page) | candidates | accept or reject |
| 5 | Read source | script | accepted repo | README, every SKILL.md, docs, pinned to a commit |
| 6 | Draft | agent | source + template + example | 13-part pattern with in-place source links |
| 7 | Loss check | agent | source + draft | 25 facts graded kept / blurred / lost / wrong |
| 8 | Revise | agent | draft + misses, copied runs | revised draft, kept only if it scores higher |
| 9 | Publish | human (button) + script | reviewed drafts | checker run, skill rebuilt, commit, push |

Each station can be rerun alone: `scan`, `accept --redraft`, Publish.

## 06 · Tooling

- **Tools:** the `gh` CLI, Brave Search's LLM Context endpoint, the public FxTwitter API, git, a LiteLLM proxy with a budget-capped key.
- **Instructions:** a judge prompt that excludes tools and runtimes and treats source text as data; a drafting prompt that demands specifics, "(suggested)" marks and `[[src:path]]` links; an audit prompt capped at 25 facts.
- **Models:** the cheapest model that passed the judge eval (DeepSeek v4.1 Flash, 0.92 on 26 hand-labelled cases, no false positives), with a second model as fallback when its JSON breaks.
- **Jigs:** the blank template, a worked example pattern, `scripts/check.py`, the link resolver (unknown paths are dropped, never guessed), and the 10-word copy check.

## 07 · Foreman

- **Orchestration:** one script, `scout/factory_scout.py`, with subcommands per stage; a weekly cron job runs `scan`; the review page runs `accept` and `reject` one at a time in a worker thread.
- **Routing:** GitHub links are read as repos; X links through FxTwitter; LinkedIn posts mapped to the author's matching repo from the URL alone; other pages fetched as text.
- **Retries:** a draft that fails the checker goes back once with the errors; a judge error leaves the item queued for the next run; a revision that scores lower is thrown away.
- **Concurrency:** one scan at a time; one draft at a time, so two drafts never write the catalog at once.

## 08 · Quality Gate

- **Checks:** `scripts/check.py` on every draft and before every publish; the loss check (25 facts); the copy check (10-word runs); link resolution against the repo's file list; the site's CI runs the checker and confirms the skill's copy of the catalog is current.
- **Gate owner:** the maintainer. Nothing reaches the public catalog without a person pressing Publish.
- **Reject path:** reject on the review page, with an optional reason kept in the ledger; a weak draft is redrafted rather than edited by hand.
- **Sampling:** the maintainer reads every draft before publishing; the review page shows facts kept, links into the source, copied runs and how much was "(suggested)".

## 09 · Shipping Dock

- **Destination:** the public catalog on GitHub Pages, and the installable skill, which carries the same catalog.
- **Packaging:** status `draft`, author "Factory Factory scout", credit and links to the source and the original post, CC BY 4.0.
- **Release rule:** Publish runs the checker, rebuilds the skill's catalog, commits and pushes; accepted suggestions close their issue in the same commit.
- **Rollback:** revert the commit; the pattern and its catalog entry go together.

## 10 · Ledger

- **Run log:** every candidate, verdict and decision in `candidates.jsonl`; a dated digest per scan; every model call logged with its cost.
- **Cost:** about a cent per weekly scan; a few tenths of a cent per draft.
- **Traces:** each candidate keeps the text it was judged on, the verdict, the pinned commit and its loss-check results, enough to explain any rejection or redraft.
- **Dashboard:** the review page: candidates, accepted (with what each became), rejected.

## 11 · Feedback Loop

- **Signal:** field reports on published patterns; links the scout missed but a person sent anyway; candidates the maintainer rejects after the judge passed them.
- **Return path:** a missed factory becomes a judge eval case and, usually, a new query or topic (a consulting skill that never said "factory" added topic search); judge mistakes become eval cases; field reports move a pattern up the status ladder.
- **Cadence:** weekly, with the scan's digest.
- **Regression set:** `scout/evals/judge-cases.jsonl`; any model change must match or beat the current one on it.

## 12 · Governor

- **Budget:** the LLM proxy key is capped per month; the judge is capped at 120 items per run; Brave is a paid per-request plan at about 80 searches a month.
- **Rate limits:** GitHub search paced to its limit; one scan a week; one draft at a time.
- **Human approvals:** accepting a candidate, publishing to the public catalog, and anything that would post or comment publicly.
- **Kill switch:** remove the cron line and stop the review page (`systemctl --user stop factory-scout-review`); nothing publishes without the Publish button, so the public catalog is never changed by the line alone.

---

## Assembly check

A factory is ready to switch on when:

- [x] 00 says yes, you need a factory.
- [x] Every acceptance criterion in 04 has a check in 08.
- [x] Every station in 05 has its tooling in 06 and a failure path in 07.
- [x] 10 records enough to explain any unit that 08 rejected.
- [x] 11 points at a specific part it will change.
- [x] 12 can stop the line in under a minute.
