# Factory Factory

Buildless static site: `index.html`, `styles.css`, `app.js`, `patterns/`. No dependencies, build step, tracking or external fonts.
Every pattern keeps the 13 headings `## 00 · The Hammer Test` … `## 12 · Governor` from `patterns/factory-factory.md`;
the builder parses them by that exact form. Part names and failure modes also live in `PARTS` in `app.js`: keep both in step.
Paraphrase the original Hammer Factory Factory post; don't copy it. Link the Internet Archive copy (the live forum is gone).
Run `python3 scripts/check.py` and `node --check app.js` after changes. Catalog entries need slug, title, kind, blurb, author, status (and based_on for forks).
Status only moves up on a field report from a non-author (see CONTRIBUTING.md). Local preview: port 8195.
