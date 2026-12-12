# MODEL_SOURCES.md template

Copy into the game's resources tree as `MODEL_SOURCES.md` and keep it
current in the same change that adds or removes a model. The
`asset_provenance_check.py` gate reads the path tokens from backticked
names and first-column table cells, so write paths exactly as they
exist on disk (folders and globs are fine).

## Template

```markdown
# Model sources

Which models are human-made and which are script-generated.
"Script-generated" covers anything made by our own scripts, tools, or
game code, including files derived from a human-made model (decimated
LODs, baked impostor cards, palette swaps).

Classification starts from `asset.generator` in every `.gltf`/`.glb`
under `resources/`: <list the generator strings your packs use, e.g.
"Blender exports are <pack A>, UniGLTF exports are <pack B>, anything
else is ours">. Derived files keep their parent's generator string and
are listed separately below.

## Model files

| Folder | What | Source |
|---|---|---|
| `models_pack/` | <pack name, licence> | human-made (<author>) |
| `models_generated/` | <what, from scripts/make_models.py> | script-generated |
| `models_pack/*_low.gltf` | LODs decimated by tools/decimate | script-generated (derived) |

## Meshes built by game code

These have no file; the game builds them at load time.

| Mesh | Code | Source |
|---|---|---|
| <terrain, ribbons, bridges...> | <file/function> | script-generated |

## Adaptation notes

Per pack or hero asset: what was changed from the stock asset
(palette, scale, proportions, LODs, collision, material retint) — or
"unmodified" with the reason that is acceptable here. An unmodified
stock asset in a hero slot is a flag to discuss, not a default.

## Lost sources

Assets whose generating script or source file no longer exists. They
are treated as human-made (unregenerable) until the source is rebuilt:
<list, or "none">.
```

## Rules that keep the manifest honest

1. **Same change, same row.** A model lands with its manifest row in
   the same commit/PR. "Will document later" is how unlisted assets
   happen; the gate fails the build until the row exists.
2. **Classify derived as generated.** Decimation, rebaking, re-paleting,
   and format conversion produce generated assets. The generator string
   will lie about this (it is inherited); the manifest must not.
3. **Record the generator.** For script-generated sets, name the script
   and where its inputs live. Reproducibility is the difference between
   a pipeline and a pile of files.
4. **Licence in the row.** Pack name and licence (CC0, MIT, purchased
   terms) sit next to the folder, so a licence question never needs
   archaeology.
5. **Dead means delete or stage.** A model nothing references is
   deleted, or explicitly marked staged with the reason and the date.
   The `--check-refs` gate uses this distinction.
6. **Units and origin are part of provenance.** Models are metres,
   +Y up, origin on the ground plane (`min_y == 0`, or a declared embed
   depth). An export in centimetres fails the gate; fix the export,
   not the level.
