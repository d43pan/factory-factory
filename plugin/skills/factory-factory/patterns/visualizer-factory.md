# Explainer Factory

> Turns a one-line question into a tested, voice-guided, single-file HTML explainer — 3D cutaway or tactile 2D — gated by headless Chrome and two fresh-context reviewers.

## 00 · The Hammer Test

- [x] Same kind of thing many times: one-line `how does X work` prompts for physical machines, devices, algorithms, data structures, protocols, or systems.
- [x] Specifiable: each explainer has a pure `simModel`, 5–7 storyboard steps, ≤2 callouts per step, telemetry, light/dark themes, and a verified challenge.
- [x] Cheaper as a line: the two engines, director shell, templates, headless Chrome gate and verifier briefs already exist; building one by hand costs days of scene, narration and QA work.

Not a fit: open-ended research where no canonical mechanism exists, live dashboards, topics whose only evidence is a screenshot, or anything that needs production credentials.

## 01 · Charter

- **Product:** one standalone offline HTML explainer with an interactive 3D cutaway or tactile 2D instrument, voiceover, telemetry, What-If variants, and a model-verified Now You Try challenge.
- **Customer:** learners, docs readers, blog readers, PR reviewers, or a Commons gallery visitor.
- **Unit of output:** one `dist/<slug>.html` plus its `review.json` and `voice.json`.
- **Throughput target:** 3–6 shipped explainers per week (suggested).
- **Out of scope:** live-updating dashboards, topics with no testable mechanism, anything requiring private production data or credentials.

## 02 · Raw Materials

- **Sources:** a one-line user prompt; real-world engineering references found by web search or official docs for named machines; the closest flagship scene in `examples/`.
- **Format:** a slug, a topic string, an optional engine hint (`A` or `C`), and mode flags such as `--fast`, `--technical`, or `--deep`.
- **Volume:** one to three prompts per session, bursty around docs or release deadlines (suggested).
- **Provenance:** for any named real-world machine, verify component placement, flow paths and 3–5 canonical numbers before writing code, and record them in a `VERIFIED_ARCHITECTURE` header; never invent a symmetric textbook diagram from memory. See [`SKILL.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/SKILL.md).

## 03 · Intake

- **Trigger:** `/visualize <prompt>` in Claude Code or Antigravity, `$visualize <prompt>` in Codex.
- **Work order fields:** slug, topic, engine, target folder, closest flagship scene, mode flags.
- **Triage:** `router.mjs` picks Engine A for physical objects and Engine C for algorithms and systems; ambiguous or low-confidence topics pass `--engine A|C` explicitly; reject topics with no mechanism or no verifiable numbers.
- **Queue:** FIFO per session, one build at a time (suggested).

## 04 · Blueprint

- **Spec format:** a pure `simModel(params, variant, t?)` in `model.mjs`, a `model.test.mjs`, a 60–140 line `scene.mjs` using only locked primitives, and a `build.mjs` with 5–7 steps via `studioPage`.
- **Acceptance criteria:**
  - `model.test.mjs` passes and covers the interesting cases.
  - `check-studio.mjs` reports zero runtime/WebGL errors, valid telemetry with no `NaN` or `?`, callout budget ≤2 with no collision or clipping, working variants and light/dark themes, and writes 4 fresh PNGs.
  - Two independent verifier verdicts pass with no blockers: one reads `model.mjs` plus config and shots, one reads only the 4 PNGs.
  - `studio-review.mjs verify` confirms SHA-256 locks for the HTML, model, shots and Chrome stamp.
  - The final build passes the fast gate after voiceover.
- **Examples:** `examples/turbofan-studio/` for rotary and aerospace, `examples/venturi-atomizer/` for vessels and fluids, `examples/lru-studio/` for tactile 2D.
- **Anti-examples:** a symmetric diagram invented from memory; hand-typed numbers in the view; callouts that collide; a builder grading its own work.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Route & scaffold | script `new-studio.mjs` [`scripts/new-studio.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/new-studio.mjs) | one-line prompt | folder with templates and engine choice |
| 2 | Ground | builder agent + web/docs | topic | `VERIFIED_ARCHITECTURE` header with 3–5 numbers |
| 3 | Read flagship | builder agent | engine | inspected golden `scene.mjs` |
| 4 | Model & test | builder agent | spec | `simModel` + passing `model.test.mjs` |
| 5 | Scene | builder agent | model | 60–140 line `scene.mjs` |
| 6 | Storyboard & build | builder agent | scene | 5–7 step `build.mjs` + `dist/<slug>.html` |
| 7 | Chrome gate | script `check-studio.mjs` [`scripts/check-studio.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/check-studio.mjs) | HTML | 4 PNGs + pass/fail stamp |
| 8 | Dual verifiers | two fresh-context agents | brief + shots | two verdicts |
| 9 | Review seal | script `studio-review.mjs` [`scripts/studio-review.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/studio-review.mjs) | `review.json` | SHA-256 verified seal |
| 10 | Voice & ship | script `studio-voice.mjs` [`scripts/studio-voice.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/studio-voice.mjs) + `build.mjs` | HTML | `voice.json` + final HTML |

Keep each station small enough to rerun alone when it fails.

## 06 · Tooling

- **Tools:** Node 24+, Chrome or Chromium, `new-studio.mjs`, `check-studio.mjs`, `studio-review.mjs`, `studio-voice.mjs`, `build.mjs`.
- **Instructions:** [`SKILL.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/SKILL.md), [`references/studio-engines.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-engines.md), [`references/studio-director.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-director.md), [`references/studio-qa.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-qa.md).
- **Models:** one focused builder; verifiers on a separate model family or stronger `pro` tier whenever available.
- **Jigs:** templates under `scripts/templates/`, the three flagship scenes, the color-lock tokens, and the `studioPage` contract.

## 07 · Foreman

- **Orchestration:** the 6-step pipeline in exact order: route, ground, read flagship, build and test, Chrome gate, dual verifiers, seal, voice and ship.
- **Routing:** `router.mjs` [`src/studio/router.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/src/studio/router.mjs) chooses Engine A or C; ambiguous topics pass `--engine` explicitly.
- **Retries:** any blocker triggers fix → rebuild → re-shoot → re-verify, up to `max_rounds = 2`; then park with the transcript.
- **Concurrency:** two verifiers run in parallel; one build runs at a time (suggested).

## 08 · Quality Gate

- **Checks:**
  - `model.test.mjs` passes.
  - `check-studio.mjs` reports zero runtime/WebGL errors, valid telemetry, callout budget ≤2 and no collision/clip, variants and light/dark themes, and 4 fresh PNGs.
  - Two disjoint verifier verdicts pass with no blockers: Verifier 1 reads `model.mjs` + config + shots; Verifier 2 reads only the 4 PNGs.
  - `studio-review.mjs verify` matches SHA-256 locks for HTML, model, shots and Chrome stamp.
  - Final fast gate passes after voiceover.
- **Gate owner:** the two fresh-context verifiers and the review script; the builder never self-grades.
- **Reject path:** blockers go back to the builder, rebuild, re-shoot, re-verify up to 2 rounds; then park for a human.
- **Sampling:** every unit gets both verifiers; no sampling.

## 09 · Shipping Dock

- **Destination:** `dist/<slug>.html`; optionally a Commons pull request via `publish.mjs` [`scripts/publish.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/publish.mjs).
- **Packaging:** one offline HTML with inlined assets, plus `voice.json`, `review.json`, and a preview image or loop.
- **Release rule:** only after the review seal and final fast gate; publish only when the user asks, after a dry-run and confirmation.
- **Rollback:** revert the publish PR or restore the previous `dist/<slug>.html`.

## 10 · Ledger

- **Run log:** per unit: slug, engine, steps, check stamp, verifier verdicts, rounds, timestamps.
- **Cost:** model spend per build, verifier tokens, human minutes.
- **Traces:** `model.mjs`, `scene.mjs`, `build.mjs`, the 4 shots, `review.json`, `voice.json`.
- **Dashboard:** pass rate, median rounds, blocker types, cost per shipped explainer.

## 11 · Feedback Loop

- **Signal:** verifier blockers and nits, reader feedback, Commons usage, eval scores.
- **Return path:** recurring blockers become checks in `check-studio.mjs` or lines in [`references/studio-qa.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-qa.md); new primitives go into [`references/studio-engines.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-engines.md); routing mistakes update [`src/studio/router.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/src/studio/router.mjs).
- **Cadence:** a weekly review of parked units and eval runs.
- **Regression set:** every recurring blocker becomes a test or check; held-out prompts live in [`evals/evals.json`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/evals/evals.json).

## 12 · Governor

- **Budget:** per-build model spend cap; monthly cap on the builder key.
- **Rate limits:** at most 2 verifier rounds per unit; one build per session (suggested); cap external calls.
- **Human approvals:** publishing to Commons, adding dependencies, changing CI.
- **Kill switch:** stop the build script or cancel the verifier agents; anyone on the team may pull it.

---

## Assembly check

A factory is ready to switch on when:

- [ ] 00 says yes, you need a factory.
- [ ] Every acceptance criterion in 04 has a check in 08.
- [ ] Every station in 05 has its tooling in 06 and a failure path in 07.
- [ ] 10 records enough to explain any unit that 08 rejected.
- [ ] 11 points at a specific part it will change.
- [ ] 12 can stop the line in under a minute.

## Sources

Built from [Aaryan1524/Visualize](https://github.com/Aaryan1524/Visualize/tree/688a8640815cfe7de3264bc7b822ca398dfc6089) by Aaryan1524, at commit `688a864` (links are pinned to it). This pattern paraphrases the repo; the files below hold the exact rules.

| Part | File | What it shows |
|---|---|---|
| 04 | [`examples/turbofan-studio/scene.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/examples/turbofan-studio/scene.mjs) | flagship 3D scene to copy before authoring |
| 04 | [`examples/lru-studio/scene.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/examples/lru-studio/scene.mjs) | flagship 2D tactile scene with lift-arc motion |
| 05 | [`SKILL.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/SKILL.md) | six-step pipeline, grounding rules and verifier order |
| 05 | [`scripts/check-studio.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/check-studio.mjs) | headless Chrome gate, telemetry checks and shot capture |
| 05 | [`scripts/studio-review.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/studio-review.mjs) | dual verifier briefs and SHA-256 review seal |
| 05 | [`scripts/new-studio.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/new-studio.mjs) | route and scaffold command for a new studio |
| 06 | [`references/studio-engines.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-engines.md) | Engine A/C primitives, routing table and color lock |
| 06 | [`references/studio-director.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-director.md) | storyboard schema, simModel contract and callout rules |
| 07 | [`src/studio/router.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/src/studio/router.mjs) | deterministic Engine A versus Engine C routing |
| 08 | [`references/studio-qa.md`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/references/studio-qa.md) | QA pipeline, verifier schema and recovery triage |
| 09 | [`scripts/publish.mjs`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/scripts/publish.mjs) | Commons dry-run, card preview and PR publish flow |
| 11 | [`evals/evals.json`](https://github.com/Aaryan1524/Visualize/blob/688a8640815cfe7de3264bc7b822ca398dfc6089/evals/evals.json) | held-out prompts and reader-first scoring criteria |
