# factory-scout

An agent that looks for factories people describe on GitHub, LinkedIn and X, and queues them for a human to
review. Nothing it finds reaches the catalog until a maintainer accepts it, reads the draft and opens a pull request.

```
scout/factory_scout.py scan            # weekly: gather, screen, judge, write a digest
scout/factory_scout.py review          # what's waiting
scout/factory_scout.py show <id>
scout/factory_scout.py add <url> [--note …]  # a link you were sent: straight into review (lnkd.in links resolved)
scout/factory_scout.py accept <id>     # drafts patterns/<slug>.md + a catalog entry crediting the source
scout/factory_scout.py reject <id> --why "framework, not a line"
scout/factory_scout.py eval --models a,b
```

## Sources

| Source | How | Cost |
|--------|-----|------|
| GitHub | repository search through the `gh` CLI, plus each README. Two kinds: keyword queries (recently pushed), and topic queries such as `topic:claude-skills` (recently created, sorted by stars), because factory-shaped agent skills rarely use the word "factory" | free |
| LinkedIn, X search | Brave's LLM Context endpoint (`/res/v1/llm/context`), restricted to `linkedin.com/posts`, `linkedin.com/pulse` and `x.com`. It returns text chunks from Brave's own index; the scout never fetches LinkedIn pages. Falls back to `/res/v1/web/search` if the plan lacks LLM Context | Brave Search plan, per request |
| X accounts | recent posts from `watchlist.csv` through the public FxTwitter API | free |

When the Brave quota or credit is used up, the scan skips web search and says so in the digest.

Before judging, an item must match `prefilter_regex` in `config.json` ("factory", or words that describe a line: pipeline, checkpoints, quality gate, stations). Items left unjudged because of the per-run cap or a judge error are judged on a later run.

## The scout is a factory too

| Part | Here |
|------|------|
| 02 Raw materials | the three sources above |
| 03 Intake | dedupe by URL against everything seen before; must mention "factory" |
| 04 Blueprint | the judge's definition: a line with inputs, stations, outputs, and a gate, loop or governor |
| 05 Stations | gather → screen → judge (LLM) → digest → human review → draft (LLM, on accept) → `scripts/check.py` |
| 08 Quality gate | the maintainer. Drafts mark everything the source didn't say with "(suggested)" |
| 10 Ledger | `candidates.jsonl` and weekly digests in `$FACTORY_SCOUT_DATA` (default `/mnt/storage/data/factory-factory/scout`) |
| 11 Feedback loop | rejections and misses become cases in `evals/judge-cases.jsonl` |
| 12 Governor | at most 60 judgements a run; a budget-capped LLM key; no posting, ever |

Model calls go through a LiteLLM proxy as flow `factory-scout` (see the iona-ai hub's `lib/flows.py`).
To run it elsewhere, replace `flows.complete` with any OpenAI-compatible client.

## Credit

Accepted patterns are paraphrased, never copied, and their catalog entry records `source` (the link) and
`credit` (who described it). The site shows "inspired by …" on the pattern.

## How accept drafts a pattern

1. **Read the whole source.** For a GitHub repo: the README, every `SKILL.md`, `AGENTS.md`/`CLAUDE.md`, and the
   markdown under `skills/`, `prompts/`, `docs/` and `evals/` (up to about 70,000 characters), all from one commit.
   For a post: its stored text.
2. **Draft** in the 13-part format, keeping exact checks, numbers and steps. Where a station or check matches a
   sub-skill, script or doc in the repo, the draft links it in place, and a `## Sources` section at the end
   lists the files worth reading next to each part. Every link is pinned to that commit, and a path the repo
   doesn't have is dropped, never guessed.
3. **Check what was lost.** A second call lists the source's 25 most important specifics and marks each kept,
   blurred, lost or wrong. Anything not kept goes back for one revision; the revision is used only if it keeps more.
4. **Check the wording.** Runs of 10+ words copied from the source go back once to be reworded.
5. `scripts/check.py` must pass at every step. The scores are stored with the candidate and shown on the
   review page.

`accept <id> --redraft` redoes an accepted pattern in place.

**Always link the original.** When a link was shared somewhere else first (a LinkedIn or X post about a repo),
the candidate keeps it as `original`; the pattern's Sources section and catalog entry link it next to the repo,
and the site shows "original post" beside the credit. For a LinkedIn post, the scout finds the repo it's about
from the post's URL alone (author handle + slug matched against that GitHub user's repos); it never loads the post.

## Ideas to improve Factory Factory

The judge also asks of every source, factory or not: does it show a tool or process idea that would
make Factory Factory itself better (the catalog, the scout, the skill, or how any factory does one of
the 13 parts)? Most sources have none. When one does, the row gets an `idea` (what, which part it
improves, a one-sentence proposal, strength 1–3) and the weekly digest lists the strongest under
"Ideas to improve Factory Factory".

    scout/factory_scout.py ideas              # new ideas, strongest first
    scout/factory_scout.py ideas <id> --done  # adopted
    scout/factory_scout.py ideas <id> --drop  # not for us

Ideas are proposals only: nothing changes until someone makes the change and marks it done.

## Hammers

When the judge says something isn't a factory but it is a single, ready-to-use tool that does one catalog
factory's job (a skill, plugin, CLI or small app), it fills `hammer`: the tool's name, what it does, which
pattern it stands in for (`instead_of`), and when you'd outgrow it. Those rows show on the review page's
**hammers** tab; *Add to hammers* appends the tool to `hammers/index.json` (linking the original and crediting
its maker), and Publish ships it with the rest. The site lists hammers under the factory they replace, and each
pattern shows its hammers right after part 00.

    scout/factory_scout.py hammers                  # candidates, strongest first
    scout/factory_scout.py hammers <id> --accept    # add to hammers/index.json
    scout/factory_scout.py hammers <id> --reject

## Review page

`scout/review_server.py` serves a phone-friendly review page on the tailnet at http://100.64.0.1:8199/
(stdlib only). Each candidate shows the judge's verdict and the source text, with Accept and Reject
buttons; Accept drafts the pattern locally (about a minute) and links to it on the preview site (:8195).
"Publish to GitHub" runs `scripts/check.py`, commits `patterns/` and pushes. Nothing goes public before that.
