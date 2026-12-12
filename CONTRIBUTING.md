# Contributing to Factory Factory

The catalog grows three ways. Pick the one that fits.

| You have… | Do this | Effort |
|-----------|---------|--------|
| A factory you've designed (or are running) | **Add a pattern**: open a pull request, or use the "New factory" issue form if you'd rather not touch git | 30–60 min |
| Run one of the patterns for real | **File a field report**: what you changed, what broke, what you'd tell the next person | 10 min |
| Spotted something wrong or missing in a pattern | **Suggest an edit**: the "Edit on GitHub" link on any pattern, or a pull request | 5 min |

Field reports matter most. They're how a pattern goes from *draft* to *field-tested*, and they're the
feedback loop (part 11) of the factory factory itself.

## Suggest a link

The smallest contribution: seen a repo, post or write-up that runs work like a production line? Open a
[Suggest a factory link](../../issues/new?template=suggest-link.yml) issue with the URL. The weekly scout reads it,
drafts the pattern (crediting the original author and linking back to the source), and a maintainer reviews it.
If it's accepted, the commit that publishes it closes your issue.

## Suggest a hammer

A hammer is a single, ready-made tool (a skill, plugin, CLI or small app) that does one factory's job well enough
that most people shouldn't build the factory. Open a "Suggest a factory link" issue titled `Hammer: <name>` with
the link and which pattern it stands in for, or add an entry to `hammers/index.json` in a pull request:
`slug`, `name`, `url` (the original), `credit`, `what` (one sentence), `instead_of` (pattern slugs), `outgrow`
(when you'd need the factory instead, starting lowercase), `added`. `python3 scripts/check.py` validates it.

## Prove the blueprint wrong

The claim is that a factory usually needs the same 12 parts. If you run a line that works well without one of
them, open a **Counterexample** issue: which part, what the line makes, and why it doesn't fail the way the
blueprint says it should. The site's "Test it against yours" section walks through the parts and links the form.

## Add a pattern

1. Start from the template. Either:
   - use **Build yours** on the site: pick the closest pattern, fill in the parts, download the `.md`; or
   - copy `patterns/factory-factory.md` to `patterns/<name>-factory.md`.
2. Keep all thirteen headings exactly as they are, `## 00 · The Hammer Test` through `## 12 · Governor`.
   The site and the checker parse them. Every section needs real content; "n/a" needs a reason.
3. Fill in part 00 honestly, including **Not a fit**. A pattern that says when *not* to use it is worth more than one that doesn't.
4. Add an entry to `patterns/index.json`:

   ```json
   {
     "slug": "your-name-factory",
     "title": "Your Name Factory",
     "kind": "One word: what it does",
     "blurb": "One or two sentences, under 200 characters: what goes in, what comes out.",
     "author": "Your name or handle",
     "status": "draft",
     "based_on": "factory-factory"
   }
   ```

   `based_on` is the pattern you started from, so the catalog keeps its family tree. New patterns start as `draft`.
5. Run the checker, then open a pull request:

   ```
   python3 scripts/check.py
   ```

## What makes a good pattern

- **Concrete.** Name real kinds of tools, real thresholds, real failure paths. "Use AI to improve quality" is not a quality gate.
- **Every acceptance criterion (04) has a check (08).** Reviewers look for this first.
- **A human where it counts.** Part 12 should say which actions always need a person.
- **No vendor ads.** Name a product only when the pattern depends on something specific to it.
- **Your own words.** Don't paste in other people's copyrighted material.

## Status, and how a pattern moves up

| Status | Means | How it gets there |
|--------|-------|-------------------|
| `template` | The blank blueprint | Maintainers only |
| `draft` | Designed, not yet reported as run | Any merged pattern |
| `field-tested` | Someone other than the author ran it and reported back | One field report from a non-author |
| `in-production` | Running for real, on a schedule, for at least a month | A field report saying so, with what the ledger (10) shows |
| `cautionary` | An example of what not to build | Maintainers, sparingly |

A maintainer updates `status` when the field report is merged. Field reports are kept in the issue
tracker under the `field-report` label and linked from the pattern's pull request history.

## Review

A maintainer checks the format (the CI checker does most of it), that 04 and 08 line up, that 00 is honest,
and that the pattern isn't a near-duplicate of one already here. If it is, we'll suggest folding it into
the existing pattern as a variant instead.

## Licence

Code (`index.html`, `app.js`, `styles.css`, `scripts/`) is MIT. Patterns in `patterns/` are
CC BY 4.0: anyone can copy and adapt them, with credit. By contributing you agree your contribution is
licensed the same way.
