# Bark and wood recipes

Compact procedural recipes, bakeable to tileable diffuse/normal/
roughness PNGs or GLSL. Frequencies are cycles per metre; the trunk
axis is +Y. Values are starting points to be corrected with
`texture_photo_check.py` against your reference under game lighting —
the game's palette wins over these numbers.

Shared construction: warp the pattern coordinates first (two noise
octaves), build relief from vertically stretched Voronoi/flake cells
(stretch factor `k` = width/height of a cell), tie each piece's colour
to its cell ID, keep fissure colour inside the fissure, and keep
specular matte. Diagnose with the symptom table at the end.

## Five bark architectures

### Oak / ash — ridged-blocky

- Warp: `10/m * 0.02`, `60/m * 0.003`.
- Voronoi plates stretched 6.7x vertically (`k=0.15`), wide stepped
  dark furrows, partial horizontal block cracks (45% coverage),
  2-layer flake cells.
- sRGB pieces: `(150,148,134)` 20%, `(108,94,82)` 20%,
  `(146,136,120)` 30%, `(130,116,100)` 30%; dark core `(22,18,16)`;
  sparse pale lichen.
- Roughness 0.95, specular 0.15.

### Ponderosa pine — plated jigsaw

- Warp: `3/m * 0.08`, `14/m * 0.014`.
- Plates 3.5x taller than wide (`k=0.28`), narrow steep rusty
  fissures, lobed flakes.
- sRGB pieces: pale `(190,175,150)` 12%, rust `(146,66,38)` 25%,
  buff `(178,130,86)` 30%, orange `(186,102,58)` 33%; rust wall
  `(150,58,24)`, pale rims `(225,215,195)`.
- Roughness 0.92, specular 0.30.

### Spruce / fir — thin grey scales

- Warp: `3/m * 0.03`, `15/m * 0.006`. **No furrows.**
- Tilted 2-layer flake scales (`S1=24`, `S2=60`, tilt 0.8) with narrow
  edge crevices; fir uses higher frequency and lower relief than spruce.
- Neutral grey base `(124,118,118)`, dark low-side cavities
  `(50,40,34)`, pale tops `(208,206,214)`.
- Roughness 0.95-1.0, specular 0.15.

### Redwood / sequoia — fibrous columns

- Macro low-frequency columns (`1.2/m` vertical, low detail so
  fissures stay continuous), stretched Voronoi strips (`k=0.03`, dome
  <= 0.25 to avoid melted wax), fine stringy fibres.
- Faces `(124,64,42)` to `(146,82,56)`, deep furrows `(24,10,6)`,
  weathered grey-brown `(140,118,106)`. Cedar/cypress desaturate
  toward grey.
- Roughness 1.0, specular 0.03.

### Stylized aspen / birch — smooth chalky white with eyes

- Unrolled cylindrical `(u, v)`; white base `(232,232,228)` to
  `(192,193,189)`.
- Dark branch-scar eyes: upper lid + dark pupil + subtle grey stain
  below. Two sets of short dark horizontal dashes kept clear of eye
  zones; tiny dark dots.
- Roughness 0.85. Relief whisper-quiet: if it needs a normal map to
  notice, it is already too much.

## Default sunlit bark HSV targets (`--colour` mode)

| Bark family | Hue (deg, when sat > 0.08) | Saturation | Value |
|---|---|---|---|
| `oak`, `ash` | 28..46 | 0.03..0.26 | any |
| `pine` | 14..28 | 0.40..0.66 | any |
| `redwood` | 10..22 | 0.45..0.70 | any |
| `spruce` | any (neutral) | 0.00..0.10 | any |
| `aspen` | any (neutral) | 0.00..0.10 | 0.55..1.00 |

```bash
python3 scripts/texture_photo_check.py --colour trunk_render.png oak
```

## Symptom -> cause -> fix

| Symptom | Cause | Fix |
|---|---|---|
| Dried-mud polygon crack net | isotropic Voronoi | stretch cells vertically (`k=0.08..0.28`) or use two tilted crest families |
| Contour lines / terraces / topographic marbling | `floor`/`fract` stepped distance fields | flake cells with per-band random phase |
| Horizontal seams across columns | phase keyed only on vertical coordinate | per-band hash in segment phase |
| Rope / worm / toothpaste ridges | domed strand profile + high wobble | flatten plateau (`top_convex <= 0.05`), steepen walls |
| Painted-on cracks / drifting colour | sampling displaced coords instead of rest/UV coords | macro pattern in rest/UV space, fine grain in displaced/world space |
| Camouflage patches | colour noise decoupled from relief | tie colour to piece/cell IDs |
| Dark halo around fissures | colouring by smooth edge distance | colour the interior wall only |
| Waxy/glowing edges | excess specular or lip brightening | matte roughness 0.85-1.0, cut lip brightness/sheen |
| Olive/khaki cast on grey bark | warmed by eye or green ground bounce | restore neutral palette, fix ambient/bounce tint first |
| Spiky silhouettes on thin branches/far props | close-up displacement scale on distant/thin mesh | scale relief down with distance and radius |

## Checking a recipe

Render a trunk section (or a test cylinder at the trunk's UV scale)
at 2 m and 15 m under game lighting, then:

```bash
python3 scripts/texture_photo_check.py trunk_render.png ref_trunk.png OUT_DIR
```

A recipe passes when the FFT peak bin and verticality land inside
tolerance at both distances. Colour can be re-gained afterwards with
`realtime-3d-lighting`'s `colour_gain_match.py`; structure cannot be
fixed by tinting.
