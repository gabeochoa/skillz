---
name: procedural-3d-surfaces
description: "Procedural and shader-driven 3D surfaces for real-time games: anti-tiling on large ground, triplanar cliffs, CPU-baked procedural textures with integer hashes, piece-tied colour, matte/wet specular discipline, and measured render-vs-reference texture checks. Use for bark, wood, rock, plaster, leather, or ground textures that tile visibly, stretch on steep slopes, look plastic/waxy, or mismatch reference photos/palettes in Raylib/Afterhours games. Not for lighting calibration (realtime-3d-lighting) or model geometry (3d-model-pipeline)."
---

# Procedural 3D surfaces — no visible repeats, no plastic

A procedural surface fails in predictable ways: the tile repeats across
a field, the cliff smears, the bark looks like camouflage, the wet rock
shines like plastic. Each failure has a structural fix and a measurement.
This skill covers both.

## Rule 1: break tiling at two scales, always

Any texture that repeats over a large surface needs breakup at a second,
larger scale, or the eye finds the period within seconds:

- Multiply the base tile by a low-frequency macro variation (±10% value,
  slow hue drift, wavelength 5-20 tiles) sampled in world space, so 2 m
  tiles never repeat identically across 200 m.
- Rotate/scale a second sample of the detail noise and combine
  (e.g. `detail = 0.6 * n(uv) + 0.4 * n(uv * 2.7 + offset)`), so the
  combined pattern's period is far larger than either tile.
- Domain-warp the sampling coordinates with low-frequency noise before
  looking up colormaps/heightmaps: `uv' = uv + warp * noise(uv * k)`.
  Warped boundaries read as geology; straight ones read as texture
  edges.

Verify with `texture_photo_check.py`: its FFT period measurement finds
the dominant repeat whether or not you can see it in a thumbnail.

## Rule 2: steep surfaces get triplanar sampling

Heightmap UVs stretch infinitely on cliffs. Where slope is steep
(`1 - N.y` large), sample the surface texture from world-space
projections instead:

```glsl
vec3 blend = pow(abs(normal), vec3(4.0));
blend /= (blend.x + blend.y + blend.z);
vec3 col = texture(tex, worldPos.yz).rgb * blend.x
         + texture(tex, worldPos.xz).rgb * blend.y
         + texture(tex, worldPos.xy).rgb * blend.z;
```

Blend by normal (blend sharpness 0.2-0.3), sharpen with the power
curve, and fade the triplanar contribution with distance if texel
density pops. The ground's flat areas keep cheap planar sampling; only
walls pay for three taps. Get the silhouette clean before reaching for
normal maps: high-frequency normals never rescue a blobby low-poly
shape, they only decorate it.

## Rule 3: procedural texture craft (CPU bakers and shaders)

For textures generated in code (CPU `Image` bakers, shader noise):

- **Deterministic integer hashes.** Use a 32-bit integer hash for value
  noise and per-piece variation:

  ```python
  # uint32 hash of (variant, index, slot) -> [0, 1)
  h = (variant * 1000003 + index * 101 + slot) & 0xFFFFFFFF
  for c in (0x85EBCA6B, 0xC2B2AE35, 0x27D4EB2D):
      h = ((h ^ (h >> 15)) * c) & 0xFFFFFFFF
  val = (h ^ (h >> 16)) / 4294967296.0
  ```

  `fract(sin(dot(p, ...)) * 43758.5453)` hashes and Halton/golden-ratio
  grids stripe and band on moving cameras and some GPU precisions;
  integer hashes are identical everywhere and seedable.
- **Piece-tied colour.** Derive per-stone, per-plank, per-tile, or
  per-bark-plate colour from the same cell IDs that form the relief, so
  colour boundaries align with geometric seams. Colour patches that
  ignore the relief read as camouflage printed on the surface.
- **No dark halo beside crevices.** Tint only the recess wall/interior,
  never a smooth distance-faded dark ring outside the crack. A dark
  outline *next to* a crack is the signature of colouring by edge
  distance instead of by the crevice itself.
- **Matte/wet restraint.** Rock roughness 0.75-0.90 (wet 0.40-0.55),
  soil 0.90-1.0, bark 0.85-1.0 with low specular (0.03-0.30). Wet
  surfaces get *darker* albedo and a *tighter, weaker* highlight,
  never a broad white sheen — broad sheen is what makes wet mud look
  like black plastic. Fade wet clearcoat to zero at grazing angles.
- **Centered multi-band height.** Center every noise/height layer
  (`N - 0.5`) and rescale once before outputting bump/normal/
  displacement maps so tops never clip flat. Terracing (visible
  contour steps) means stepped distance fields or one dominating
  octave; washboard banding means a periodic component is running
  across the grain — rotate or warp it.

## Rule 4: measure against the reference, in the render

A texture file cannot be judged in isolation: lighting, distance, and
mip filtering change what players see. Render (or screenshot) the
surface at gameplay distance and compare against the reference photo or
palette bounds:

```bash
python3 scripts/texture_photo_check.py render.png ref.png OUT_DIR
python3 scripts/texture_photo_check.py --colour trunk.png oak
```

The checker gates mean luma (±15), near-black/highlight fraction
ratios, per-band saturation over 7 fixed luminance bands, gradient
verticality on a 900x596 resample (bark grain runs vertically — a
transposed texture fails even with perfect colours), and the FFT
radial peak bin (features at the wrong scale) plus orientation peak.
`--colour` mode checks a crop against sunlit bark HSV presets
(oak/pine/spruce/redwood/aspen) with no reference photo. Tolerances
live in `--tol-json`; widen them deliberately for stylized targets
and version the widening with the art.

## Bark and wood

Species recipes (oak/ash plates, ponderosa puzzle bark, spruce/fir
scales, redwood/cedar fibrous strips, aspen/birch smooth pale trunks)
and the symptom -> cause -> fix table are in
`references/bark-and-wood-recipes.md`. Two rules span all species:
colour tied to the relief pieces (Rule 3), and vertical grain structure
preserved from trunk base to crown — horizontal banding on a trunk is
always an artifact, never a species trait.

## Workflow

1. Name the surface and its viewing distances (close inspection vs
   50 m set dressing get different budgets).
2. Build relief first (height/normal), colour tied to relief second,
   roughness/specular last and weakest.
3. Render at the nearest and farthest gameplay distances; run the
   checker at both. Tiling visible at far distance is a macro-breakup
   problem; mush at near distance is a texel-density problem.
4. Screenshot under the game's real lighting (see
   `realtime-3d-lighting`): a surface that only works in the texture
   preview does not work.

## Output when invoked on a surface

1. **Checker report** — render vs reference/palette numbers and the
   side-by-side sheet.
2. **Fixes by rule** — which rule each change addresses (tiling,
   triplanar, hash, piece-tied colour, specular), with before/after
   checker numbers.
3. **Distance evidence** — near and far renders, not one hero close-up.

## Anti-patterns

- One tile, no macro breakup, "players won't notice" (they will; the
  FFT already has).
- Heightmap UVs on cliffs, justified by "the texture is stretched
  everywhere anyway".
- `fract(sin(...))` hashes in shipped shaders.
- Camouflage colour patches floating free of the relief.
- Broad white specular on wet stone and mud.
- Judging a texture in an image viewer instead of in the lit scene.
