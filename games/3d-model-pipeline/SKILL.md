---
name: 3d-model-pipeline
description: "glTF model pipeline gates for real-time 3D games: 6-view review sheets with a 1.8 m human scale figure, grounding and triangle-budget checks, and a provenance manifest gate that separates human-made from script-generated models and flags unlisted, floating, wrong-unit, or dead assets. Use when adding or reviewing .gltf/.glb props, generated-model batches, KayKit/Kenney-style packs, or MODEL_SOURCES upkeep in Raylib/Afterhours games. Not for tree-shape validation (realtime-foliage-impostors) or texture quality (procedural-3d-surfaces)."
---

# 3D model pipeline — every model listed, grounded, human-scaled

Model bugs that reach playtests are rarely modelling bugs. They are
pipeline bugs: a prop exported in centimetres, a rock floating 40 cm
over the riverbed, a pack asset nobody recorded the licence for, a
generated file regenerated over a hand-tuned one. This skill gates the
pipeline with two pure-Python tools that run anywhere — no engine, no
Blender.

## Gate 1: the 6-view sheet with a human in it

```bash
python3 scripts/model_review.py resources/models_generated/valley \
  --out /tmp/valley_sheet.png --scale-figure 1.8
```

Every model gets front/back/left/right/top/three-quarter orthographic
views at one shared scale, flat Lambert shading, back faces culled by
winding (inside-out geometry shows as holes), a ground line at y=0, and
a 1.8 m human silhouette standing at `max_x + 0.15 * width` in the
front and side views. The figure joins the panel bounding box only
when it is smaller than 4x the model; for tiny props (mugs, bottles)
it moves to an inset with a true-scale bar so the prop stays legible.
`{sheet}_metrics.json` records per-model stats including
`ground_ok = abs(min_y) <= 0.02`. All meshes/primitives merge, and
`.glb` containers run through the same pipeline as `.gltf`.

Review the sheet, not the file list. The figure makes the classic
defects unmissable:

- boulders that tower over the figure where a knee-high rock was meant;
- buildings whose door is half the figure's height;
- props hovering above the ground line or sunk through it.

The same run gates mechanically (exit 1): floating `min_y > 0.05 m`,
buried below the `--embed` allowance, non-finite vertices, `--max-tris`
budget, `--height-range` sanity. Props *designed* to sink into terrain
(boulders, stumps: 10–30% of height is typical) declare it with
`--embed`, per batch, so the allowance is reviewed rather than assumed.

## Gate 2: provenance — human-made vs generated, everything listed

Keep a `MODEL_SOURCES.md` in the resources tree that answers, for every
model file: where did it come from, is it human-made or
script-generated, and under what terms. Template and adaptation rules
are in `references/model-sources-template.md`. Then gate it:

```bash
python3 scripts/asset_provenance_check.py --models-dir resources/ \
  --manifest resources/MODEL_SOURCES.md \
  --code-dirs src,resources/maps --max-dim-m 60
```

The checker fails on: models no manifest entry covers (exact path,
folder, or glob), grounding outside `min_y ∈ [-0.15, 0.05]`,
bounding-box outliers beyond `--max-dim-m` (default 60 m) or under
1 cm, generator mismatches (manifest claims human-made but
`asset.generator` is a script, or claims generated but the generator
is a human exporter — derived `_low`/`_LOD` files keep the parent
generator and are exempt), and unreadable files. It warns on stale
manifest entries and, with `--code-dirs`, models no code or data file
references — dead assets quietly eating the <1 GB RAM budget.
`--strict` promotes warnings to failures for release branches;
`--allow-grounding <glob>` declares the legitimate exceptions (birds,
hanging props, centre-origin packs) at the call site where reviewers
can see them. Backdrop-scale set pieces raise `--max-dim-m`
deliberately rather than silently passing.

Classification discipline:

- Classify by the glTF `asset.generator` string first (the checker
  reports it per model), then correct by hand where a derived asset
  (decimated LOD, rebaked card) inherits its parent's generator string.
  Derived files are generated assets even when their parent was
  human-made.
- A stock pack asset pasted in unmodified is a design decision to
  record, not a default: note what was adapted (palette, scale, LODs,
  collision) or that nothing was, and why that is acceptable for this
  prop.
- Regeneration must be reproducible: the generating script and its
  inputs are the source; the `.gltf` is a build artifact. If a script
  is lost, the manifest says so (that asset is now effectively
  human-made — nobody can regenerate it).

## Consumers

- **Cartographer**: generated valley models come from
  `scripts/make_valley_models.py`; `scripts/preview_valley_models.py`
  renders the in-repo contact sheet this skill's `model_review.py`
  generalizes (same idea, plus the scale figure, budgets, and gates).
  `resources/MODEL_SOURCES.md` is the manifest; run the provenance gate
  over `resources/` before release builds (memory budget: <1 GB RSS).
- **PharmaSea**: generated props from `scripts/make_generated_models.py`
  with sheets from `scripts/preview_generated_models.py` (adapted from
  Cartographer's preview). Same gates, pub-scale height ranges (bar
  props, stools, barrels live in 0.3–1.2 m; a 4 m barrel is a unit bug).
- **New games**: adopt the two gates and the manifest template from the
  first imported pack onward; retrofitting provenance after hundreds of
  files land is archaeology.

## Workflow for a model batch

1. Generate or import into a staging folder, not straight into
   `resources/`.
2. `model_review.py` sheet + gates; fix scale/origin/budget at the
   generator, never by hand-editing the `.gltf`.
3. Add manifest rows (source, human/generated, adaptation note).
4. `asset_provenance_check.py` over the whole resources tree — the new
   batch must not break coverage for the old ones.
5. Wire the models in game code; `--check-refs` goes green only when
   something references them (or the manifest marks them staged).

## Output when invoked on a model set

1. **Sheet** — the 6-view PNG with scale figures, plus per-model dims
   and tri counts.
2. **Gate table** — grounding, budget, height-range results; every
   `--embed`/`--allow-floating` exception named with its reason.
3. **Provenance diff** — manifest rows added/changed, unlisted or dead
   assets found, classification calls made (especially derived assets).

## Anti-patterns

- Reviewing models one at a time in a DCC viewport with no human scale
  reference in frame.
- Fixing a floating prop by moving it in the level editor instead of
  fixing the export origin (the next placement floats again).
- A manifest that lists folders nobody can map to files, or files
  nobody listed.
- Treating a decimated/rebaked derivative as human-made because its
  generator string says so.
- Shipping unreferenced models "just in case" against a memory budget.
