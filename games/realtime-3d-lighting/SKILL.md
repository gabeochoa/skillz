---
name: realtime-3d-lighting
description: "Real-time 3D game lighting discipline for Raylib/GLSL: fix sun, ambient, and exposure before touching materials; aim light from cast shadows; calibrate lit:shadow contrast within half a stop and anchor key surfaces; never copy photo sRGB as albedo — measure the rendered frame and compute gains. Use for scenes that look too dark, blown out, flat, or inconsistent across levels/times of day, day/night and indoor/outdoor transitions, point-light budgets, or lighting shader changes. Not for 2D UI contrast (layout-qa) or texture authoring itself (procedural-3d-surfaces)."
---

# Real-time 3D lighting — light first, measured in stops

Most "the materials look wrong" reports are lighting problems wearing a
material costume. This skill fixes the order of operations and gives
every judgement a number: stops for contrast, percent for anchors,
fractions for crushed and blown pixels.

## Rule 1: light before materials

Fix, in this order, before retinting any texture or albedo:

1. Sun/directional direction and elevation.
2. Ambient/hemisphere fill level and colour.
3. Point-light placement, radius, and falloff.
4. Exposure and tone mapping (the final multiplier everything passes
   through).

Only when those four are locked do material colours mean anything,
because every albedo is multiplied by all of them. A texture tuned under
a wrong sun is wrong under every other sun.

## Rule 2: aim the sun from cast shadows

Read light direction off the shadows in the reference, not off a compass
guess: a vertical object of height `H` casting a shadow of length `L`
gives sun elevation `atan(H / L)`; azimuth is opposite the shadow's
travel direction on the ground. Avoid flat behind-camera light (sun
within ~30° of camera forward) unless front-lit is the intent: it
flattens modelling, hides relief, and makes every surface read at one
value. Raking light from the side is what makes terrain, bark, and
cloth read as three-dimensional.

## Rule 3: calibrate contrast with one lit/shadow pair and one anchor

Pick, on the *same surface material* (a wall, a ground plane):

- a **lit** patch and a **shadow** patch — their linear-luminance ratio
  is the scene's contrast;
- an **anchor** patch: a key surface whose brightness defines exposure
  (sunlit ground outdoors; the main work surface indoors).

Against a reference frame, the rendered ratio must land within
**±0.5 stop** of the reference ratio
(`stops = log2(render_ratio / ref_ratio)`), and the anchor's median-val
ratio within **[0.88, 1.12]**. Fix direction matters: stops above +0.5
(too harsh) -> raise ambient fill or `lightWrap`; below -0.5 (too
flat) -> cut ambient fill to 0.3-0.5x before touching albedo. Set
exposure last from the anchor; never darken shadows by painting dark
textures or lowering sun elevation alone. Without a reference, the same
measurements still gate mean luma ([35, 215]), crushed shadows
(< 12/255, <= 15%), blown highlights (> 242/255, <= 8%), and anchor
spread across shots in one group.

```bash
python3 scripts/lighting_measure.py --batch shots.json
python3 scripts/lighting_measure.py shot.png --ref ref.png \
  --lit 40:40:100:80 --shadow 40:40:200:80 --anchor 60:30:150:200
```

`shots.json` is the canonical multi-level/day-night set: one entry per
level × time state, grouped so spread is measured where it matters.
Regressions like "dusk too bright, dawn blown out" show up as group
spread and blown fractions, not as vibes.

## Rule 4: never copy a photo's sRGB as albedo

A photograph's pixel already includes *its* lighting, exposure, and
tone curve. Pasting it as a texture albedo multiplies your lighting on
top of theirs. Instead:

1. Render the surface under the game's live shaders.
2. Measure the rendered patch against the reference patch, both relative
   to their anchor patches (so exposure differences cancel).
3. Apply the computed per-channel gain to the material/albedo.

```bash
python3 scripts/colour_gain_match.py --render shot.png --ref ref.png \
  --spec patches.json --overlay patches_overlay.png
```

`patches.json` names an exposure anchor box (`w:h:x:y`) and per-surface
parts (`bark`, `foliage`, `general`) sampled by boxes or 3px
centerlines. Statistics are trimmed (dstats: circular hue, median S/V,
linear mean over the 25-75th luminance percentile), sky pixels are
filtered, and bark patches get an Otsu two-cluster split so sky/foliage
bleed does not poison the sample. Each part is gated (bark: hue
<= 15°, |ds| <= 0.15, |val_ratio-1| <= 0.50; foliage/general: 12°)
with a tighter AIM band for "close". Check the `--overlay` image:
every numbered patch must sit on its intended surface before trusting
a gain. With a `--probe` render (albedo multiplied by k=1.5) the
script solves the affine sheen model `pixel = g*D + S` so specular
floors do not distort gains; if the target sits at/below the sheen
floor it says so — lower specular before retinting. Gains are clamped
proportionally into [0.2, 4.0]; a gain pinned at the clamp is a
lighting problem announcing itself: go back to Rule 1. For stylized
games the "reference" is the palette target frame, not a photo — the
arithmetic is identical.

## Rule 5: transitions and budgets are lighting too

- **Indoor/outdoor handoffs** (PharmaSea `roofRects[8]` masking direct
  sun indoors, `lightRects[8]` + `lightsPerBuilding` = 8 handing off
  to indoor point lights): shoot frames straddling the boundary and
  measure both sides. The classic failure is a one-frame exposure step
  at the doorway. Verify half-Lambert contrast
  (`sunDiffuseIntensity` vs `ambientColor`) and day-to-night
  readability under `post_processing.fs` bloom + `SATURATION_FACTOR
  1.1`. Current `Phase1LightingTuning`: ambient {0.22,0.23,0.27},
  sun {1.0,0.98,0.92} from {0,40,0}, diffuse 0.45, spec 0.05, point
  diffuse 0.85.
- **Day/night** (Cartographer `timeOfDay`, `lightWrap`, `ambient` in
  `lighting.fs`; `paletteLut`/`toneMap`/`distanceHaze` in
  `world_composite.fs`): test morning (08:30-09:30), dusk, and the
  darkest-moon night floor (path still separates from verge), and
  check dawn/dusk clipping with the blown fraction, not by eye.
  Anchor spread per level across the full cycle belongs in the batch
  spec. Test all levels when editing shared `lighting.fs` or
  `world_composite.fs`.
- **Point-light budgets**: Cartographer's `MAX_POINT_LIGHTS` is 16 —
  verify smooth fadeout beyond the cap; fade lights by
  distance/importance before the cap instead of popping the 17th.
  Verify with a shot that crosses the cap.
- **Post filters** (Mailboy `VhsFilter`: saturation
  `1.12 + 0.18*uSax`, contrast 1.05, scanlines, vignette): judge
  contrast *after* the final filter. The foreground glowing target
  desk must pop cleanly above corridor walls/carpet across all 6 floor
  palettes and Fever mode; anchor it in the filtered frame.

GLSL recipes (half-Lambert, distance falloff, ACES-ish tone map, WebGL
1.0 variants) and per-game uniform tables are in
`references/raylib-glsl-lighting.md`.

## Workflow

1. Capture the canonical set (see `3d-lookdev-loop` game adapters).
2. Run `lighting_measure.py`; fix in Rule-1 order until stops, anchor,
   crushed/blown, and group spread pass.
3. Only then run `colour_gain_match.py` per surface and apply gains to
   materials.
4. Re-capture and re-measure. Lighting changes are shared-shader
   changes: the full set re-shoots every time.

## Output when invoked on a scene

1. **Measurements table** — per shot: ratio, stop delta, anchor delta,
   crushed/blown fractions, pass/fail.
2. **Fix order applied** — which Rule-1 knobs moved, in order, and the
   before/after numbers.
3. **Material gains** — per surface, the computed RGB gain and where it
   was applied; any gain beyond 0.5–2.0 called out as a lighting fix
   instead.
4. **Transition evidence** — doorway/day-night/budget-boundary shots
   measured, not just the noon hero shot.

## Anti-patterns

- Retinting textures to fix a dark scene (the next level has a different
  sun and inherits the wrong albedo).
- Copying reference-photo pixel values into albedo textures.
- Judging exposure on one noon shot while dawn clips and night crushes.
- Behind-camera sun that flattens every surface to one value.
- Letting the 17th point light pop instead of fading by importance.
- Measuring the raw render when players see the post-filtered frame.
