# Factory Factory

Blueprints, in markdown, for building the thing that builds the thing. Inspired by Benji Smith's
"Why I Hate Frameworks" (the hammer factory factory, 2005).

- `patterns/*.md`: one file per factory pattern. All use the same numbered sections, `## 00 · The Hammer Test`
  through `## 12 · Governor`, so they can be compared, forked and parsed. `patterns/factory-factory.md` is the
  blank template; `patterns/index.json` is the catalog.
- `index.html`, `styles.css`, `app.js`: a buildless static site with the story, an interactive diagram of
  the twelve parts (pull one out and see which defect you get), a pattern viewer, and a builder that writes
  your own `factory.md`.

Run it locally: `python3 -m http.server 8195` in this folder, then open http://127.0.0.1:8195/.
It must be served over HTTP; opening `index.html` as a file can't fetch the patterns.

## Contributing

See `CONTRIBUTING.md`. In short: add a pattern (pull request or the "New factory" issue form), file a field
report after running one, or suggest an edit. `python3 scripts/check.py` validates every pattern and the
catalog; CI runs it on each pull request. Patterns move from `draft` to `field-tested` to `in-production`
only on field reports from people other than the author.

The site's GitHub links (Edit on GitHub, field reports, Propose for the catalog) stay hidden until
`<meta name="ff-repo" content="owner/repo">` in `index.html` names the public repo.

Licences: code MIT (`LICENSE`), patterns CC BY 4.0 (`patterns/LICENSE.md`).
