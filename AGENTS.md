# Factory Factory

Buildless static site: `index.html`, `styles.css`, `app.js`, `patterns/`. No dependencies, build step, tracking or external fonts.
Every pattern keeps the 13 headings `## 00 · The Hammer Test` … `## 12 · Governor` from `patterns/factory-factory.md`;
the builder parses them by that exact form. Part names and failure modes also live in `PARTS` in `app.js` and in `plugin/skills/factory-factory/references/parts.md`: keep all three in step.

The installable skill (`plugin/`) ships a copy of `patterns/` and `scripts/check.py`. After committing catalog changes, run `python3 scripts/build_skill.py` and commit `plugin/` too; CI runs `--check`. The review page's Publish does this itself.
Paraphrase the original Hammer Factory Factory post; don't copy it. Link the Internet Archive copy (the live forum is gone).
Run `python3 scripts/check.py` and `node --check app.js` after changes. Catalog entries need slug, title, kind, blurb, author, status (and based_on for forks).
Status only moves up on a field report from a non-author (see CONTRIBUTING.md). Local preview: port 8195.
The MCP server (`mcp/server.py`, stdlib only) is its own Coolify app at factoryfactory.dev/mcp and reads the same patterns/, hammers/, tricks/; keep its tools in step with the README list.
Deploys: the repo is iona-so/factory-factory (public). Both Coolify apps (factory-factory-site, factory-factory-mcp) clone it as a public repo and redeploy from a GitHub push webhook, not the Coolify GitHub app.
