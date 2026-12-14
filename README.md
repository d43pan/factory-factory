# Factory Factory

Blueprints, in markdown, for building the thing that builds the thing. Inspired by Benji Smith's
"Why I Hate Frameworks" (the hammer factory factory, 2005). Made by [Iona, LLC](https://iona.so).

- `patterns/*.md`: one file per factory pattern. All use the same numbered sections, `## 00 · The Hammer Test`
  through `## 12 · Governor`, so they can be compared, forked and parsed. `patterns/factory-factory.md` is the
  blank template; `patterns/index.json` is the catalog.
- `index.html`, `styles.css`, `app.js`: a buildless static site with the story, an interactive diagram of
  the twelve parts (pull one out and see which defect you get), a pattern viewer, and a builder that writes
  your own `factory.md`.

Run it locally: `python3 -m http.server 8195` in this folder, then open http://127.0.0.1:8195/.
It must be served over HTTP; opening `index.html` as a file can't fetch the patterns.

## Install as a skill

Let your agent interview you instead of filling in the form: it looks at your project for work that repeats,
runs the Hammer Test, designs the factory in 13 parts from the nearest pattern, and can scaffold a runnable
skeleton (foreman, station stubs, quality gate, ledger, budget caps, STOP-file kill switch).

```
/plugin install factory-factory --marketplace iona-so/factory-factory
```

Codex, OpenCode and any agent that reads `~/.agents/skills` (all of them found on the machine, in one go):

```
curl -fsSL https://raw.githubusercontent.com/iona-so/factory-factory/main/install.sh | sh
```

`--project` installs into the current repo's `.agents/skills` and `.claude/skills` instead; `--only codex,opencode`
limits it; `--uninstall` removes it. Checked here: Codex reads `.agents/skills`; OpenCode and Claude Code read
`.claude/skills`.

It works on one project, several, or everything: `scripts/harvest.py` reads git history and, with permission,
agent session histories (Claude Code, Codex, OpenCode; Gemini CLI, Aider and shell best-effort), locally and
read-only, and the skill turns the recurring work into a factory and looks up how others do the same thing.

Older Claude Code: `claude plugin marketplace add iona-so/factory-factory`, then
`claude plugin install factory-factory@factory-factory`. Claude.ai: upload
[factory-factory-skill.zip](https://github.com/iona-so/factory-factory/releases/download/skill-latest/factory-factory-skill.zip)
under Customize → Skills. Other agents: copy `plugin/skills/factory-factory/` into your skills folder.

The skill carries its own copy of the catalog; `python3 scripts/build_skill.py` refreshes it from the last
commit, and CI fails when it's out of date.

A second skill, `tricks-of-the-trade`, installs alongside it: prompts from `tricks/index.json` for when you
already have the tool and just need a tip.

## MCP server

Any MCP client can use the catalog without installing anything: `https://factoryfactory.dev/mcp`
(Streamable HTTP, read-only, no sign-in).

```
claude mcp add --scope user --transport http factory-factory https://factoryfactory.dev/mcp
```

Tools: `list_patterns`, `get_pattern`, `get_blueprint`, `hammer_test`, `find_hammers`, `find_tricks`,
`check_factory`. It's `mcp/server.py`, standard library only; run it locally with `python3 mcp/server.py`
(port 8796). It serves the same `patterns/`, `hammers/` and `tricks/` as the site and stores nothing.
Reading your own projects and agent history stays with the skill.

## Contributing

See `CONTRIBUTING.md`. In short: add a pattern (pull request or the "New factory" issue form), file a field
report after running one, or suggest an edit. `python3 scripts/check.py` validates every pattern and the
catalog; CI runs it on each pull request. Patterns move from `draft` to `field-tested` to `in-production`
only on field reports from people other than the author.

The site's GitHub links (Edit on GitHub, field reports, Propose for the catalog) stay hidden until
`<meta name="ff-repo" content="owner/repo">` in `index.html` names the public repo.

Licences: code MIT (`LICENSE`), patterns CC BY 4.0 (`patterns/LICENSE.md`).
