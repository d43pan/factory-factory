# Launch Factory

> Turns "it works" into "the right people know it exists": one positioning brief, a readiness gate, a listing kit, and launch pieces for each channel, sent on a schedule a human approves, then handed to the post-launch factory.

## 00 · The Hammer Test

- [x] Same kind of thing many times: anyone who ships more than one product or feature a quarter launches the same way each time (a post, a few communities, a few directories, a list), and improvises it each time.
- [x] Specifiable: a launch can be written down beforehand. Who it's for, the one-line pitch, where it goes, what each place's rules allow, when, and what counts as it working.
- [x] Cheaper as a line: the pitch, listing copy at each length limit, and per-channel drafts are the same work every launch; only the facts change.

Not a fit: your first product ever (just launch it by hand and learn the channels); a launch that is mostly paid ads (that's a campaign, with its own budget owner); press and analyst launches that run through relationships; anything you would be embarrassed to have an agent draft.

## 01 · Charter

- **Product:** a launched product or feature, with every launch piece approved, sent and logged.
- **Customer:** the maker launching it; through them, the people the product is for.
- **Unit of output:** one launch: a brief, a readiness verdict, a listing kit, one piece per chosen channel, a schedule, and a two-week result.
- **Throughput target:** a launch prepared in a day of agent time and an hour of human time (suggested).
- **Out of scope:** paid ads; buying lists or upvotes; posting under anyone else's name; mass cold email; anything a channel's rules forbid.

## 02 · Raw Materials

- **Sources:** the product itself (site, README, repo, app store page); the maker's own words about it (a blog draft, notes, a voice memo); past launches and how they did; each channel's posting rules.
- **Format:** markdown and HTML from the product; text from the maker; a channel list with rules and limits.
- **Volume:** one product per launch; 5–20 channels (suggested).
- **Provenance:** every claim in launch copy traces to the product or the maker's own words. Numbers (users, stars, sources) carry their date.

## 03 · Intake

- **Trigger:** the maker says "launch X", or the software factory ships something marked launch-worthy.
- **Work order fields:** what's launching; the date wanted; the audience in one sentence; the goal (users, signups, stars, feedback); the maker's own description if one exists.
- **Triage:** a small change becomes a changelog line, not a launch; a feature gets a short launch (owned channels only); a new product gets the full line.
- **Queue:** one launch at a time per maker; a run folder per launch, `launches/<date>-<slug>/`.

## 04 · Blueprint

- **Spec format:** `brief.md` (product marketing context: one-liner, who it's for, the problem, what's different, who it's not for, proof, the maker's own phrases); `readiness.md`; `listing-kit.md`; `channels.md`; one draft per channel; `schedule.md`; `results.md`.
- **Acceptance criteria:** (a) the brief names one audience and one job, and every launch piece serves it; (b) the readiness gate passes: the product is reachable, does one thing completely, has a link preview, a way to try it in one step, and a way to measure it; (c) listing copy exists at the lengths directories ask for (under 10 words, 60, 160 and about 500 characters) and the variants differ by channel; (d) each channel piece follows that channel's rules and is written in the maker's voice; (e) every claim is true and dated; (f) the original inspiration and any reused work are credited and linked.
- **Examples:** a launch where the owned post went first and every rented and borrowed piece pointed back to it.
- **Anti-examples:** the same paragraph pasted into twelve places; a launch to a site that doesn't load; a Show HN written as an ad; asking friends for upvotes.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Brief | agent, maker corrects | product + maker's words | `brief.md` |
| 2 | Readiness gate | script + agent | the live product | `readiness.md`: pass, or the list of what to fix first |
| 3 | Fix | software factory, or by hand | readiness failures | the fixes, shipped |
| 4 | Listing kit | agent | brief | tagline, copy at each length, categories, assets list |
| 5 | Channel plan | agent | brief + channel rules | `channels.md`: owned, rented, borrowed; tier and date for each |
| 6 | Drafts | agent; maker's own text where the channel is personal | kit + plan | one draft per channel |
| 7 | Approve | human (maker) | drafts | approved, edited or cut, per piece |
| 8 | Send | human, or a script with the maker's token | approved pieces + schedule | posted links |
| 9 | Watch | script | posted links | `results.md` at day 1, 7 and 14 |
| 10 | Hand-off | agent | results | the post-launch factory's first sweep, plus lessons for the next launch |

## 06 · Tooling

- **Tools:** a link-preview and page checker (HTTP status, title, description, og:image); the channel list with each place's rules; GitHub CLI for list pull requests; the blog's content API; a scheduler.
- **Instructions:** brief prompt (ask for the maker's own words first; never invent proof); per-channel draft prompts with that channel's rules and length; a voice rule (the maker's text verbatim on personal channels, only adapted for length).
- **Models:** a mid-size model for drafts; a cheap model for rule checks.
- **Jigs:** the brief template; the listing-kit template; the channel tier table (owned → rented → borrowed, launch week → rolling); the results table.

## 07 · Foreman

- **Orchestration:** stations in order; drafts for different channels run in parallel; nothing goes to station 8 without station 7.
- **Routing:** the triage size decides which tiers run: feature = owned only; product = owned, rented, then borrowed.
- **Retries:** a failed readiness check sends the launch to station 3 and stops the line; a draft that fails a channel rule is redrafted once, then flagged for the maker.
- **Concurrency:** one launch per maker at a time; owned post first, then the rest, spaced over days, never all in one hour.

## 08 · Quality Gate

- **Checks:** (a) a reviewer agent confirms each piece serves the brief's audience and job; (b) the readiness script passes; (c) a script checks each length limit and that no two channel variants are identical; (d) a rule check per channel (self-promotion rules, title format, link rules), and the maker reads every piece; (e) every number in a draft matches the brief's dated facts; (f) every draft that builds on someone's work links it.
- **Gate owner:** the maker. Nothing is posted without their yes, piece by piece.
- **Reject path:** a cut piece is dropped from the schedule; an edited piece goes back through (c)–(e).
- **Sampling:** every piece, every launch.

## 09 · Shipping Dock

- **Destination:** owned first (the maker's blog, site, list), then rented (the maker's own social accounts), then borrowed (communities, directories, curated lists).
- **Packaging:** each piece ready to paste or to send through an API, with its link and the time to send.
- **Release rule:** the maker approves each piece; communities that discourage self-promotion get participation, not posts.
- **Rollback:** delete or edit the post; withdraw the list pull request; a correction note on the owned post if a claim was wrong.

## 10 · Ledger

- **Run log:** per launch: brief version, readiness result, pieces drafted, approved, cut, and sent, each with its link and time.
- **Cost:** agent cost per launch; the maker's minutes per launch.
- **Traces:** the run folder holds every draft, its edits, and why a piece was cut.
- **Dashboard:** results per channel at day 1, 7 and 14: visits, signups, stars, installs, replies.

## 11 · Feedback Loop

- **Signal:** which channels brought people who stayed; the pieces the maker rewrote most; comments that showed the pitch missed.
- **Return path:** channels that brought nobody drop a tier next time; the maker's rewrites become examples in the draft prompts; a missed pitch updates the brief template.
- **Cadence:** at day 14, and before the next launch.
- **Regression set:** the briefs and approved pieces of past launches.

## 12 · Governor

- **Budget:** agent spend per launch capped (suggested $2); no money spent on ads, boosts or listings without the maker's say.
- **Rate limits:** at most a few posts a day, spaced; one submission per community or list; never repost where you were removed.
- **Human approvals:** every piece before it's posted; every paid listing; any message to a person.
- **Kill switch:** clear the schedule (one file) and nothing more goes out; posted pieces stay, and can be deleted by hand.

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

- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1) by Corey Haines (MIT): marketing skills for Claude Code and other agents.
  - Its [launch skill](https://github.com/coreyhaines31/marketingskills/blob/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1/skills/launch/SKILL.md) gives the owned / rented / borrowed channel split and a readiness gate built on Jason Cohen's Simple, Lovable, Complete (stations 2 and 5).
  - Its [directory-submissions skill](https://github.com/coreyhaines31/marketingskills/blob/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1/skills/directory-submissions/SKILL.md) gives the listing kit at fixed lengths, different copy per directory type, and the rule not to submit before the landing page is ready (stations 2 and 4).
  - Its [product-marketing skill](https://github.com/coreyhaines31/marketingskills/blob/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1/skills/product-marketing/SKILL.md) gives one shared context document every other step reads, kept in the customer's own words (station 1).
- [sirius93/cope](https://github.com/sirius93/cope) ("Create Once, Post Everywhere"): one canonical brief per idea, every format generated from it, and never auto-publishing (stations 1, 6 and 8).

## How others do it

| Source | What they make | Worth copying | Part |
|---|---|---|---|
| [marketingskills: launch](https://github.com/coreyhaines31/marketingskills/blob/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1/skills/launch/SKILL.md) | launch plans for SaaS products | channel tiers, readiness gate, launch-day checklist | 05, 08 |
| [marketingskills: directory-submissions](https://github.com/coreyhaines31/marketingskills/blob/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1/skills/directory-submissions/SKILL.md) | directory listings | listing kit at fixed lengths, per-type positioning | 04, 06 |
| [sirius93/cope](https://github.com/sirius93/cope) | one idea into many posts | one brief, many formats, review before posting | 04, 09 |

**marketingskills**: copy the channel split and the readiness gate. Adapt the directory list to where your audience actually is; for agent tools that's curated GitHub lists and skill registries more than SaaS directories. Skip the SEO-first rules (alternatives pages, template galleries) for small launches.

**COPE**: copy the single brief and the review step. Skip generated images unless a channel needs them.
