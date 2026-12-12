# Creature Motion Factory

> Turns one AI video of a creature filmed from two cameras in one frame into a game-ready animation on its own skeleton, with a numeric gate between the clip and the GLB.

## 00 · The Hammer Test

- [x] Same kind of thing many times: moves on a rigged creature — roars, slams, rears, take-offs, stomps, walks — about 5 per creature, and the same line runs again for every new creature.
- [x] Specifiable: a move is one action sentence dropped into a fixed prompt template, and the gates are numbers (paw agreement ≥ 0.8, `front_x` ≤ 3 px, `side` ≤ 8.5 px).
- [x] Cheaper as a line: about $3 all in for a usable move, and roughly $17 plus a couple of hours for a fresh creature carrying 5 moves, against hand-keying every frame.

Not a fit: eight-legged walking (the two views disagree, 0.36–0.49), lying-down and death poses, bird wings (15–30 px off), tail swipes, moving one creature's animation onto another, and light browser files (55,000–60,000 triangles with 4K textures, no LODs).

Start cheap: fit the dragon's roar on the CPU in about 90 seconds from `examples/dragon_roar/det.npz` before spending anything on fal, and copy the closest example config rather than starting from an empty `assets/`.

## 01 · Charter

- **Product:** one named, game-ready animation clip per move, on a rigged creature, exported as a GLB any engine plays.
- **Customer:** game and mod developers who need a non-humanoid — dragon, spider, wolf, demon — to move.
- **Unit of output:** one captured move: a folder `runs/<c>/clips/<move>_s<seed>/` that survives the gates and is listed in `picks/<c>.json`.
- **Throughput target:** about 5 moves per creature; expect about 7 clips per usable move.
- **Out of scope:** retargeting between creatures, eight-legged locomotion, bird wings, tail swipes, lighter meshes.

## 02 · Raw Materials

- **Sources:** one concept image turned into a textured mesh (Tripo H3.1, $0.40 with HD texture), the creature's `creature.json` and `rig.json`, and AI video clips generated on fal.
- **Format:** a textured GLB mesh; configs in metres, measured in the prepped mesh — forward is -Y, the creature's left is +X, up is Z, and the floor sits at z = 0; clips are 1280×720, 5 s MP4s with both views in one frame.
- **Skeleton spec:** `joints` maps a name to [x, y, z]; every `_L` joint is mirrored to `_R` (x negated) unless you give the `_R` yourself — give both for asymmetric meshes like the dragon's wings. `bones` are [name, head joint, tail joint, parent], first bone the root. `limits_deg` is per bone name or per stem without `_L`/`_R`, as a pair of bounds per axis in degrees; a mirrored pair of bones turns about the same local Z, so when a stem's Z range isn't symmetric, spell out each side separately, mirrored.
- **Paint and feet:** each limb gets its own paint group — a colour plus the bones it covers — with left and right never sharing a colour and every colour well separated (eight used in the examples: #F53CD1 pink, #2F6BFF blue, #FFD21F yellow, #19D3E0 cyan, #FF7A1A orange, #2BD94A green, #9B4DFF purple, #FF2B2B red); `feet` names the paw joints the sync score uses.
- **Layout:** a 1280×720 frame split so the two view widths add to 1280 — 420 + 860 for a long, narrow quadruped, 640 + 640 for a broad one — with `M_PER_PX` giving the metres each pixel covers in both halves, and `GROUND_V` the pixel row the ground sits on. Leave margin: at its largest pose the creature's height should stay below roughly `GROUND_V × M_PER_PX × 0.85`, its width below `W_FRONT × M_PER_PX`, and its length below `W_SIDE × M_PER_PX`.
- **Volume:** two seeds per move to start; 58% of captured clips passed the checks in the ten-creature run (193 of 335).
- **Provenance:** `picks/provenance.json` logs, for every shipped creature, which concept prompt and model started it, which mesh model built it, and for each clip the video model, seed and prompt as written. Check MiniMax H3's community licence and fal's terms before shipping, and say so if you use real animal mocap (AI4Animation's dog data is non-commercial).

## 03 · Intake

- **Trigger:** someone writes `prompts/<c>/<move>.txt` with `tools/make_prompt.py` and quotes the cost before any fal call.
- **Work order fields:** creature name, move name, the action as one sentence, the video model (`h3max` by default), the seeds, and the quoted price.
- **Triage:** reject an action that doesn't start and end in the rest pose, that names limbs differently from `colour_code`, or that adds fire, smoke, dust or a weapon; reject a clip whose split screen drifts, whose limb colour swaps, whose body count changes, or whose creature turns to face another way.
- **Queue:** one creature at a time, moves in the order they will ship; two seeds per move before anything else.

## 04 · Blueprint

- **Spec format:** the prompt template — the model appears twice and must be animated as shown, front camera on the left, side camera on the right, both locked, the same instant in both halves; the creature stays as described; limbs keep their colour codes and never trade sides; the body count holds; then the action; it stays on the spot; a single continuous 5 s shot at natural speed.
- **Acceptance criteria:** paw agreement ≥ 0.8, or `None` for a foot that barely moves; `front_x` ≤ 3 px and `side` ≤ 8.5 px on confident readings only (above 0.3); `seam_jump_vs_median_step` near 1 (0.54–1.12 across the shipped packs); worst foot slide about 2 cm a step or less; limb paint gone from the GLB and every clip plays in an engine.
- **Examples:** the dragon's take-off scored 1.00, the spider's rear-up 0.99, the demon's wing beat 0.99.
- **Anti-examples:** a clip whose divider moves or whose view zooms; a run that passes the numbers but looks like a fast walk; a fit that stays standing while the clip rears; a limb half painted because the paint group missed a bone.

## 05 · Stations

| # | Station | Worker (agent / script / human) | Input | Output |
|---|---------|----------------------------------|-------|--------|
| 1 | Mesh | Tripo H3.1 on fal, or your own GLB | one FLUX 3 concept image | textured `model.glb` |
| 2 | Prep | [`blender/prep_mesh.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/blender/prep_mesh.py) via `tools/prep.sh` | mesh + `prep` config | real size, facing -Y, `views.png` |
| 3 | Skeleton | human or agent, then [`blender/build_rig.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/blender/build_rig.py) | `rig.json` | `rigged.blend`, `rig_info.json` |
| 4 | Paint + reference | [`blender/render_ref.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/blender/render_ref.py), `tools/compose_ref.py` | rigged rig | `runs/<c>/ref/ref.png` |
| 5 | Prompt | [`tools/make_prompt.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/make_prompt.py) | `creature.json` + action sentence | `prompts/<c>/<move>.txt` |
| 6 | Film | [`mocap/generate.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/mocap/generate.py) on fal | ref.png + prompt | 5 s MP4 per seed |
| 7 | Clip check | human or agent eyes | MP4 | keep / reroll |
| 8 | Dataset | [`blender/render_dataset.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/blender/render_dataset.py) | rigged.blend | 2,200 pose pairs with true joints |
| 9 | Reader | [`mocap/train.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/mocap/train.py) | dataset | `reader.pt` |
| 10 | Read | [`mocap/detect.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/mocap/detect.py) | clip + reader + ref.png | `det.npz` |
| 11 | Fit | [`mocap/solve.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/mocap/solve.py) | det.npz + rig_info.json | `motion.json` |
| 12 | Score | [`tools/score_takes.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/score_takes.py) | every take | `takes.csv` |
| 13 | Pack | `tools/shape_pack.py`, `blender/pack_glb.py` | `picks/<c>.json` | `<c>.glb` |

Station notes:

- **1 · Mesh.** Tripo H3.1 on fal costs $0.40 with an HD texture and takes a single FLUX 3 concept image: a plain three-quarter view against a neutral backdrop, the entire body visible, each limb held clear of the others. Fire, smoke, capes, weapons and long hair hide joints later — leave them to game VFX.
- **2 · Prep.** `tools/prep.sh` writes `views.png` (side, front, top, 10 cm grid). Check the head is on the right in the side view, the feet rest at z = 0, and a left/right pair sits level in the front view; Tripo's alignment can leave the model rotated a few degrees, so adjust `rotz_deg` until both feet line up — the demon wanted -73 rather than -90.
- **3 · Rig.** [`blender/build_rig.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/blender/build_rig.py) welds the seam vertices before anything else (Tripo cuts the mesh along every texture seam, and without the weld a bending joint rips the thighs open), then skins with automatic weights, smooths the result and caps each vertex at 4 bones. Look at `testpose_front.png` and `testpose_side.png`: a bent limb should hold together, with only the painted region following the bone.
- **8 · Dataset.** `tools/dataset.sh <c> 2200 3` renders 2,200 poses through 3 Blender processes, about 25 min on one RTX 4090. Half the poses are drawn evenly across each joint's limits and half hover near the rest pose; the pelvis occasionally rears up; half get motion blur from a random velocity; lighting, yaw (±30°, occasionally ±70°), placement and time off the ground all vary at random. Interrupted renders resume.
- **9 · Reader.** `tools/train.sh <c> 20 20` trains 20 epochs in 17–20 min, holds out 4%, rewrites the checkpoint each epoch, and prints held-out error per epoch in layout pixels.

Keep each station small enough to rerun alone: a bad fit is re-solved from `det.npz` without re-reading the clip, and a bad clip is rerolled without touching the reader.

## 06 · Tooling

- **Tools:** Blender 5.x on PATH (or `BLENDER=/path/to/blender`), a Python 3.11 venv with torch 2.11 cu128, a fal key in `.env`, and an NVIDIA GPU (12 GB is the floor for reader training; 24 GB is the comfortable size). There is no cloud version; without the card it doesn't run.
- **Instructions:** the six skills — [`skills/anymove-rig/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-rig/SKILL.md), [`skills/anymove-film/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-film/SKILL.md), [`skills/anymove-reader/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-reader/SKILL.md), [`skills/anymove-capture/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-capture/SKILL.md), [`skills/anymove-pack/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-pack/SKILL.md), [`skills/anymove-lora/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-lora/SKILL.md) — plus [`docs/PIPELINE.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/docs/PIPELINE.md) for what each stage reads and writes.
- **Models:** Tripo H3.1 for the mesh, FLUX 3 for the concept image, MiniMax H3 Max for the clip (best view sync so far), DINOv2 ViT-B/14 with registers for the reader.
- **Jigs:** copy the closest example config — [`assets/wolf/creature.json`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/assets/wolf/creature.json) (quadruped), `assets/dragon` (quadruped with wings), `assets/spider` (eight legs), `assets/demon` (biped with wings and tail) — and start `rig.json` from [`assets/dragon/rig.json`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/assets/dragon/rig.json). The prompt template and `picks/<c>.json` are the other two fixtures.

## 07 · Foreman

- **Orchestration:** one shell script per stage (`tools/prep.sh`, `rig.sh`, `dataset.sh`, `train.sh`, `film.sh`, `capture.sh`, `pack.sh`), every output under `runs/<c>/`.
- **Routing:** the creature name selects `assets/<c>/creature.json`; without `MOCAP_CREATURE` every module falls back to the wolf's layout, so set it when calling `python -m mocap...` by hand.
- **Retries:** two seeds per move to start; a move that fails six seeds is probably one the method can't do — tell the person, drop it or flag it, and stop spending.
- **Concurrency:** one GPU. Render the dataset first, or train beside at most two Blender renders on a 24 GB card, or everything stalls.

## 08 · Quality Gate

- **Checks:** `paw` ≥ 0.8, `front_x` ≤ 3 px, `side` ≤ 8.5 px, all three on confident readings only (above 0.3); `pop` and `swap_suspect` flags; `seam_jump_vs_median_step` near 1; worst foot slide ≤ about 2 cm; paint removed and every clip plays in an engine. Thresholds and their meaning are in [`docs/PACKS.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/docs/PACKS.md).
- **Reading the paw score:** at 0.8 and above the two halves agree and the take is worth keeping. Between 0.5 and 0.8, open `showcase.mp4` — usually a single limb has gone wrong. Below 0.5 the video model has animated each half separately, so generate the clip again. A `None` means that foot hardly moved (think planted feet during a roar), and the reprojection error is the number to judge that take by.
- **Reading the reprojection error:** good clips usually landed at 1–3 px for `front_x_only` and 2–8 px for `side`; read the number against how large the creature appears — the demon fills 412 px of height, which makes its 8.4 px roughly 2% of its own height.
- **Feet:** they slide 1–2 cm a step and nothing pins them yet; about 2 cm of worst slide is as good as it gets today, so a pass on slide is a pass on the current best, not on perfection.
- **Gate owner:** [`tools/score_takes.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/score_takes.py) writes the numbers, but a human still has to watch `showcase.mp4` — a pass is a shortlist, not a yes.
- **Reject path:** reroll the clip with new seeds. When the fit itself is wrong, [`skills/anymove-capture/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-capture/SKILL.md) lists the fixes: `--fix-swaps` trades near and far legs when the heights suggest the reader confused them — on one clip it "corrected" labels that were already right, so inspect first, and it takes its pairs from `creature.json`'s `paint` groups; `--joint-weight` and `--joint-sigma` weight one chain by name prefix (they didn't rescue the T-rex's tail swipe); `--no-align` turns off the time warp for clips whose halves were already synchronised and where warping made things worse; `"fix_front_swaps": true` for clips where the paint vanished and the front half trades feet; widen `limits_deg` when the clip sits or rears but the fit refuses to leave its stance.
- **Debugging a bad fit:** [`tools/fit_check.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/fit_check.py) draws readings as rings and fitted joints as dots per frame; [`tools/plot_heights.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/plot_heights.py) charts each joint's height in each view across the clip, so a lag or a swap appears as two curves that never meet.
- **Sampling:** every passing take gets a human look at `showcase.mp4` before it is written into `picks/<c>.json`.

## 09 · Shipping Dock

- **Destination:** `runs/<c>/pack/<c>.glb` into an engine or viewer; picks marked `flagged` go to `<c>_flagged.glb`, not the main pack.
- **Packaging:** named animations with the limb paint removed, plus `clips/<Name>.json` per shaped clip, `shape_report.json` (loop starts, seam sizes, root speed) and `locomotion.json` (speed, stride, cadence, airtime, slide).
- **Release rule:** manual. A person writes `picks/<c>.json` and runs `tools/pack.sh <c>`. Each key becomes an animation name inside the GLB; `take` is the folder under `runs/<c>/clips/`; `loop` searches for the start and length whose two ends agree most closely, then distributes the remainder so the wrap doesn't pop; `skip` drops the opening frames while the move leaves the reference pose (12 by default); `cycle` sets the frame range of loop lengths to try, shortest to longest (20–96 by default); `locomotion` also writes `<Name>_Root` with root motion while the plain version stays on the spot; `start` and `end` trim a one-shot by hand, otherwise it is trimmed to the action automatically; `flagged` marks a near miss.
- **Root motion:** clips are shot in place, so the planted feet drift backwards as one, treadmill-style; each frame the shaper picks the stillest planted foot, reads its speed as the ground's, and shifts the root by that amount instead.
- **Rollback:** edit `picks/<c>.json` and repack. The same mesh and `motion.json` files reproduce a pack byte for byte — the T-rex was rebuilt and matched exactly.

## 10 · Ledger

- **Run log:** `runs/<c>/` per stage, `takes.csv` per take, `shape_report.json` and `locomotion.json` per pack.
- **Cost:** about $0.26 per 5 s clip, about $1.80 of clips per usable move, about $3 all in; about $17 per new creature with 5 moves; a LoRA is $0.01 a step, about $12 for 1,200 steps.
- **Traces:** `det.npz`, `overlay.mp4`, `motion.json` and `showcase.mp4` — enough to see why a fit was rejected, with [`tools/fit_check.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/fit_check.py) and [`tools/plot_heights.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/tools/plot_heights.py) for the frame-by-frame view.
- **Dashboard:** pass rate against the 58% baseline, cost per usable move, moves dropped per creature.

## 11 · Feedback Loop

- **Signal:** which takes pass, which moves never pass, what the engine shows when the pack plays, and the exam score in centimetres (the wolf came in at a mean 3D joint error of 0.94 cm across a 1.6 m body).
- **Return path:** a move that keeps failing goes into 00's not-a-fit list; a reader that misses a pose gets wider joint limits and a retrain; foot slide wants an IK pass; colour swaps are the trigger to train a LoRA.
- **The LoRA step:** build the set from 15–20 clean captures (paw agreement 0.8 or more), each one re-rendered in Blender through both layout cameras on the painted rig and mirrored left to right with the colour words swapped, so 19 motions give 38 clips that are in sync by construction. Pack it, run a 1-step debug pass ($0.01) and open `debug_dataset.zip` to check both views are still whole, then train 1,200 steps at rank 32, lr 2e-4, trigger word `TWOCAM` — about $12 and 2 h on fal. A/B it against plain H3 on held-out moves, seed for seed: plain H3 swapped limb colours on 2 of 5 wolf clips, the LoRA on 0 of 5.
- **Cadence:** after every creature pack, and after every LoRA A/B on held-out moves.
- **Regression set:** the exam in [`mocap/exam.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/mocap/exam.py) — a made-up motion with known joints, rendered, read back and scored in centimetres — plus the wolf's 4 held-out moves.

## 12 · Governor

- **Budget:** quote the cost before any fal call and confirm before a batch; about $0.26 a clip, about $3 a usable move, about $17 a creature.
- **Rate limits:** one GPU; two seeds per move in flight; one creature at a time.
- **Stop rule:** six failed seeds on one move means the move may be one the method can't do — tell the person, drop it or flag it, and stop spending.
- **Human approvals:** any fal spend beyond a single clip, publishing the pack on Patch, and the licences (MiniMax H3 community licence, fal terms).
- **Kill switch:** stop the fal queue or kill the training process. A `setsid` LoRA run keeps going on fal and can be re-attached with `mocap.lora resume`, so stop it there too. Anyone on the team may pull it.

---

## Assembly check

A factory is ready to switch on when:

- [ ] 00 says yes, and the move is not on the not-a-fit list.
- [ ] Every acceptance criterion in 04 has a check in 08.
- [ ] Every station in 05 has its tooling in 06 and a failure path in 07.
- [ ] 10 records enough to explain any take 08 rejected.
- [ ] 11 points at a specific part it will change.
- [ ] 12 can stop the line in under a minute.

## Sources

Built from [patch-gg/anymove](https://github.com/patch-gg/anymove/tree/8b42c4818ea702de90edd7f2cb22195b6a34dbf0) by patch-gg, at commit `8b42c48` (links are pinned to it). This pattern paraphrases the repo; the files below hold the exact rules.

| Part | File | What it shows |
|---|---|---|
| 00 | [`skills/anymove/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove/SKILL.md) | which step next, costs, setup, hardware check |
| 05 | [`docs/PIPELINE.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/docs/PIPELINE.md) | file-by-file contract: layout, stages, reader and fit internals |
| 05 | [`skills/anymove-reader/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-reader/SKILL.md) | 2,200-pose dataset, 20 epochs, held-out errors, exam |
| 05 | [`skills/anymove-film/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-film/SKILL.md) | prompt template, model choices, clip rejection rules |
| 05 | [`skills/anymove-rig/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-rig/SKILL.md) | rig.json, joint limits, paint, framing, seam merge |
| 05 | [`mocap/solve.py`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/mocap/solve.py) | the two-view fit: time warp, triangulation, annealed loss |
| 08 | [`skills/anymove-capture/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-capture/SKILL.md) | paw bands, reprojection ranges, bad-fit fixes, debug views |
| 08 | [`docs/PACKS.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/docs/PACKS.md) | take thresholds, picks fields, loop seams, foot slide |
| 10 | [`picks/provenance.json`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/picks/provenance.json) | what made each shipped creature: prompts, models, seeds |
| 11 | [`skills/anymove-lora/SKILL.md`](https://github.com/patch-gg/anymove/blob/8b42c4818ea702de90edd7f2cb22195b6a34dbf0/skills/anymove-lora/SKILL.md) | LoRA data, debug pass, training settings, A/B results |
