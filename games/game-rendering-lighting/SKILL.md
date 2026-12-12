---
name: game-rendering-lighting
description: Use when lighting or rendering looks wrong in any engine: a scene too dark or blown out, a tone mapper shifting colors, shadows with acne or peter-panning, GI not converging, volumetric fog too costly, lightmaps slow to bake, a mobile build over budget, or choosing a renderer and quality tiers. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Rendering and Lighting (engine-agnostic)

Adapted from `scenario-godot-rendering-lighting` (Scenario Labs, MIT) —
the expert knowledge distilled out of its Godot-specific implementation.
The Godot original proves each claim live in Godot 4.7.2 with measured
numbers; this version keeps the numbers and the checks, and leaves the API
calls to your engine.

Expert level here means the renderer is a measured choice, not a default:
every effect carries its GPU cost at the target resolution, every light
carries its shadow cost, and the look is judged from captures, not from
the editor viewport.

## Stance (the expert delta)

1. **Lightmaps are the fastest global illumination, nine times out of
   ten.** Realtime GI roughly halves the frame rate; voxel GI holds
   60 to 80 fps on the original's machine. Lightmaps cost bake time,
   not frame time.
2. **Pick the tone mapper by what it does to your palette.** AgX had the
   lowest p95 frame time, never clipped, and kept orange orange; Filmic
   and ACES pushed orange toward yellow. Test on your own palette, not
   on a neutral ramp.
3. **Volumetric fog is the most expensive single effect.** At 1080p a
   512-depth fog cost +3.9 ms; 256 cost +1.5 to 2.7 ms; 64 cost +0.2 to
   1.1 ms. Use 64 or 128 on mobile, 256 at most on desktop, and set
   anisotropy 0.7 for god rays.
4. **SDFGI converges in about 30 frames; capture after 40.** Bounce
   feedback defaults to 0.5; above that it risks runaway brightness.
   Capture the probe state after convergence, not on frame 1.
5. **Shadow bias 0.05, blur 2 to 3.** The default bias of 0.1
   peter-pans; 0.05 holds contact without acne on the original's scenes.
   Directional max distance defaults to 100; outdoors use 400.
6. **Lights per mesh is a real limit.** Mobile allows 8 omni plus 8
   spot lights per mesh; high-end allows 512. A spot shadow fails above
   89 degrees. Count lights per mesh, not per scene.
7. **Effect costs are small individually and stack.** At 1080p: SSIL
   +1.4 to 1.7 ms, SSR +0.9 to 1.3, SDFGI +0.7 to 1.1, SSAO, glow, TAA,
   SMAA and MSAA 2x each under 0.8 ms. Budget the sum, not the single
   effect.

## Establish first

- Target hardware and frame budget (16.67 ms at 60 fps, 33.33 at 30).
- Renderer per platform (high-end desktop, mobile on phones,
  compatibility on web).
- Scene type (indoor, outdoor, mixed) and palette (warm oranges are
  the tone-mapper test).
- Whether the scene is static enough to bake lightmaps.
- Quality tiers (low, high, ultra) and what each may spend.

## Workflow

1. **Baseline.** Clean project copy, renderer confirmed, scene audit.
   GATE: audit saved; physics engine and renderer confirmed.
2. **Light the scene.** Directional sun, ambient, then fill. Bake
   lightmaps where the scene is static; use realtime GI only where the
   scene moves. GATE: bake time recorded (Low preset 3.6 to 15 s on the
   original's scenes); frame time within budget.
3. **Tone map.** Capture the same frame under each tone mapper; compare
   the palette swatches. GATE: orange stays orange; no clipped whites.
4. **Fog and volumetrics.** Set fog depth by tier; measure GPU cost at
   the target resolution. GATE: cost within the effect budget.
5. **Shadows.** Set bias 0.05, blur 2 to 3, directional distance 400
   outdoors. Count shadowed lights per mesh. GATE: no acne, no
   peter-panning, light count within the per-mesh limit.
6. **Effects stack.** Enable effects one at a time, measure each, sum
   the stack. GATE: total within the effects budget; tiers recorded
   (low 1.5 / 0.62 ms, high 2.9 to 4.3 / 1.73, ultra 3.6 to 4.85 /
   1.64 ms at high-end / mobile in the original).
7. **Look.** Windowed captures, contact sheet, open it. GATE: the look
   matches the reference; nothing regressed.

## Numbers

| Value | Measured (original's machine) | Relative to |
| --- | --- | --- |
| Lightmap bake, Low preset | 3.6 to 15 s | per scene |
| Realtime GI | roughly halves fps | vs lightmaps |
| Voxel GI | 60 to 80 fps | same scenes |
| Volumetric fog at 1080p | 512: +3.9 ms; 256: +1.5 to 2.7; 64: +0.2 to 1.1 | per depth |
| Fog anisotropy for god rays | 0.7 | — |
| SDFGI convergence | about 30 frames; capture after 40 | — |
| Bounce feedback | 0.5 default; above risks runaway | — |
| Shadow bias / blur | 0.05 / 2 to 3 (default bias 0.1) | — |
| Directional max distance | 100 default; 400 outdoors | — |
| Lights per mesh | mobile 8 omni + 8 spot; high-end 512 | — |
| Spot shadow | fails above 89 degrees | — |
| Effect GPU ms at 1080p | SSIL +1.4 to 1.7; SSR +0.9 to 1.3; SDFGI +0.7 to 1.1; SSAO / glow / TAA / SMAA / MSAA 2x each under 0.8 | — |
| Quality tiers, GPU ms high-end / mobile | low 1.5 / 0.62; high 2.9 to 4.3 / 1.73; ultra 3.6 to 4.85 / 1.64 | — |

## Quality gates

- **Measurable:** frame time within budget on the target class; effect
  stack summed and within budget; light count per mesh within the
  limit; bake time recorded.
- **Visual:** before-and-after contact sheet opened; tone-mapper
  comparison opened; fog and shadow captures opened. Look for acne,
  peter-panning, color shift, and fog banding.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Realtime GI everywhere | frame rate halved | lightmaps for static scenes |
| Default shadow bias | floating shadows (peter-panning) | bias 0.05 |
| Fog depth 512 on mobile | +3.9 ms for fog alone | 64 or 128 on mobile |
| Capturing GI on frame 1 | dark or blotchy probes | capture after 40 frames |
| Bounce feedback above 0.5 | runaway brightness | keep at 0.5 |
| Spot shadow over 89 degrees | missing shadows | keep under 89 degrees |
| Judging the tone mapper on a neutral ramp | orange turns yellow in game | test on your palette |
| Counting lights per scene | a mesh over the limit flickers | count per mesh |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_rendering` Python toolkit, GDScript AgentKit code,
`WorldEnvironment` / `LightmapGI` / `VoxelGI` / `SDFGI` API calls, and
headless `godot` test runs. What remains is the part that transfers: the
lightmap-first rule, the tone-mapper test, the fog and shadow numbers,
and the effect-stack budget. If you later adopt a specific engine,
re-attach that engine's API to each check — the numbers don't change.
