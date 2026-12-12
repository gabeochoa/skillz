# Game adapters

The loop needs three things from a game: a deterministic capture command
that writes named PNGs, an audit entry point for class-of-problem checks,
and a frame-sequence capture for temporal checks. Concrete wiring and
technical profiles for the three current games below; adapt the
pattern, not the paths, for new games. All three are C++ + Raylib +
Afterhours ECS, +Y up, right-handed.

## Cartographer (`~/p/cartographer`)

Stack: C++23, Raylib + Afterhours, 28 GLSL 330/410 shaders in
`resources/shaders/`, macOS `-O2` + Windows Zig cross-build. Maps (10):
`park`, `valley`, `redrock`, `islands`, `belize`, `cloudmoor`, `gym`,
`museum`, `lod_test`, `measurement`. Standing constraints:
`max_slope_angle = 35°`, dry-land BFS `h >= 0.4 m`, <1 GB RSS per level,
240 fps Valley / 60 fps editor, `[post-demo]` features gated by
`features::post_demo_enabled()`, one PR per change, 1-1 pixel matching
on perf passes.

Build/test (always `nice -n 19`, `-j4`):

```bash
nice -n 19 make -j4 test-opt-build
nice -n 19 python3 scripts/run_tests_parallel.py \
  --exe output/opt/cartographer.exe --headless tests   # 173 E2E tests
python3 scripts/audit_all.py
```

- Capture: `python3 scripts/capture_map_review.py`,
  `scripts/capture_park_review.py`, `scripts/capture_rendering_study.py`,
  `scripts/look_review.py`, and visual E2E shots under `tests/visual/*.e2e`
  (including `screen_luma_range.e2e`, `demo_smoke.e2e`,
  `demo_gating.e2e`). Always include cross-level shots of `park`,
  `valley`, and any touched biome when editing shared shaders.
- Audits: `scripts/audit_all.py` (10 audits: `audit_placements`,
  `audit_walkback`, `check_demo_content`, `check_e2e_placement`,
  `check_tree_field_models`, `valley_ground_audit`,
  `valley_props_audit`, `valley_terrain_audit`, `valley_water_audit`).
  A new defect class becomes a new audit there.
- Key shaders/uniforms: `lighting.fs` (`lightDir`, `lightColor`,
  `ambient`, `lightWrap`, `useSplatMap`, `useTerrainNormalMap`,
  `terrainRock`, `MAX_POINT_LIGHTS` 16, `timeOfDay`, `barkTone`,
  `canopyUnderside`, `sampleTerrainColormap()` with 2-octave
  domain-warped sampling), `world_composite.fs` (`paletteLut`,
  `toneMap`, `useBloom`, `useFog`, `fogColor`, `distanceHaze`,
  `aerialBlue`), `cards.fs` (octahedral impostors: `grid`, `tile`,
  `atlasCols/Rows`, `octa_encode/decode`, `sample_view` returning
  premultiplied `vec4(c.rgb * c.a, c.a)`; baked by `tools/bake_cards.cpp`
  via `make bake-cards` into `resources/cards/`), `grass.vs`
  (`instPos`, `instPack`, `grassVariety`, `windGust`, `lodPass`,
  `lodRanges`, `tuftHash`, `bladeLod`).
- Models: `resources/MODEL_SOURCES.md` separates human-made
  (`models_kaykit/`, `models_kenney/`) from generated
  (`models_generated/`, `models_birds/`, `cards/`). Valley heightmaps
  pack 16-bit height across R+G channels (`terrain_audit.py` reads
  them natively); water ribbons in `maps/<map>/water.json` are draped
  `[x, z, width, lift]` strips.
- Scale cue: the player is 1.8 m; model sheets from the
  `3d-model-pipeline` skill carry the same figure.

## PharmaSea / Pub Panic! (`~/p/pharmasea`)

Stack: C++20, Raylib 4.5 + Afterhours + Steam GNS, 5 GLSL 330 shaders,
Clang `makefile`. Camera `GameCam` (`src/camera.cpp`, fovy 45, pos
(0,10,10)); pub interior + exterior + day/night cycle.

```bash
make                    # -> ./pharmasea.exe
./pharmasea.exe --tests-only    # or -t; no branching in tests
python3 scripts/make_generated_models.py [module]
python3 scripts/preview_generated_models.py [OUT_PNG]
```

- Capture: `./pharmasea.exe --tests-only` E2E captures under
  `tests/e2e/`; model sheets from `scripts/preview_generated_models.py`
  (adapted from Carto's `preview_valley_models.py`, writes
  `tests/e2e/generated_models_contact.png`); day and night pub
  interior/exterior shots.
- Canonical shots: exterior day, exterior night, interior roof-cut,
  one mid-transition frame. Lighting changes re-shoot all four — the
  indoor/outdoor handoff is where regressions hide.
- Shaders/uniforms: `lighting.fs` + `src/lighting_runtime.cpp`
  (`lightType` 0=dir/1=point, `lightDir`, `lightPos`, `lightColor`,
  `ambientColor`, `sunDiffuseIntensity`, `sunSpecIntensity`,
  `pointDiffuseIntensity`, `shininess`, `useHalfLambert`,
  `roofRects[8]` masking sun indoors, `lightRects[8]` +
  `lightsPerBuilding` 8, `pointLightsPosRadius[64]`,
  `pointLightsColor[64]`). Current `Phase1LightingTuning`:
  ambient {0.22,0.23,0.27}, sun_pos {0,40,0}, sun_color
  {1.0,0.98,0.92}, sun_diffuse 0.45, sun_spec 0.05, point_diffuse
  0.85, half-Lambert on. `post_processing.fs`: 5x5 bloom,
  `SATURATION_FACTOR = 1.1`, colorblind stub.
- Assets: `resources/models/{generated,kaykit,kennynl,converted}/`,
  `resources/blender_files/`, `resources/ui/`, `resources/images/`.
  Generated models are pure Python + Pillow (`.gltf` + `.bin` +
  `generated_palette.png`).
- Audits: `scripts/generate_modeltest_e2e.py` for model test coverage;
  provenance/scale from `3d-model-pipeline`'s
  `asset_provenance_check.py`.

## Mailboy (`~/p/mailboy`)

Stack: C++23, Raylib 5.5 + Afterhours + Emscripten WebGL
(`#version 100` + `#version 330`), `Makefile`. First-person on-rails
90s office hallway: 64 m loop, 6 floors = 6 instrument tracks,
480x270 retro render target, 0 external 3D models (Raylib primitives +
CPU-baked `OfficeTex` via `texHash(x, y, seed)` in `src/render.h`:
6 floor carpets, wall, windowGlass, ceiling, fabric, laminate,
corkboard, steel, box, envelope, plaque), 32 m coworker detail LOD,
76 m desk cull.

```bash
make test                              # 23-flow headless E2E
./output/mailboy --screenshots <dir>   # 12 deterministic frames
make web                               # Emscripten build
```

- Capture: `./output/mailboy --screenshots <dir>` renders 12
  hidden-window fixed-state PNGs (including `09_play_hallway.png`)
  from the shell without a GUI. Archive the whole set every
  checkpoint; verify the hallway frame, menu, win, and per-floor
  palettes. Judge at final VHS-filtered output, never pre-filter
  (`VhsFilter`: `uTime`, `uAlive`, `uSax`, `uBeat`, `uLines`,
  chromatic aberration, saturation `1.12 + 0.18*uSax`, contrast 1.05,
  scanlines, vignette).
- Temporal: consecutive hallway frames at 120 Hz beat-reactive
  lighting feed `motion_stability_check.py`; the 32 m coworker LOD
  switch is the classic pop to watch.

## Adding a new game

1. Add a capture command that writes deterministically named PNGs with
   no manual camera work. If the game cannot do this yet, that is the
   first task — the loop cannot run on hand-taken screenshots.
2. Name the canonical shots in `work/shotlist.json` (a
   `lighting_measure.py` batch spec doubles as this).
3. Point class-of-problem audits at the game's existing audit/test
   entry point so new audits run with the suite, not beside it.
4. Record the game's shader uniform names and standing constraints
   here, so lighting/surface work starts from the real knobs.
