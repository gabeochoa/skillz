---
name: game-shaders
description: Use when writing or fixing shaders in any engine: a shader that compiles but draws wrong, a uniform that does nothing, water or dissolve effects, transparent sorting, instance uniforms, compute shaders, shader baking or precompilation, or a first draw that hitches. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Shaders (engine-agnostic)

Adapted from `scenario-godot-shaders` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2 with measured numbers; this
version keeps the numbers and the checks, and leaves the API calls to your
engine.

Expert level here means the shader is code first and a picture second:
it compiles headless before it is ever drawn, its cost is measured per
pass at the target resolution, and its failure modes are named (a uniform
that does nothing, a transparent pass that sorts wrong, a time value that
wraps).

## Stance (the expert delta)

1. **Code first, compile then draw.** Compile every shader headless
   before opening a window. In the original, 11 shaders across 3
   renderers compiled in 1.3 s headless. A first windowed draw costs
   far more (Metal 7.5 s, Mobile 5.3 s, Compatibility 1.6 s) — that is
   pipeline warm-up, not shader cost.
2. **World space for world effects, object space for object effects.**
   A dissolve or triplanar effect in object space moves with the mesh;
   in world space it stays put. Pick by what must stay still when the
   object moves.
3. **Water noise is a product of two pans, raised to a power.** The
   recipe that held up: two scrolling noise samples multiplied together,
   then `pow(..., 1.25)`. A single pan looks like sliding wallpaper.
4. **HDR plus emission plus glow is the cheap bloom.** Push the
   emissive color above 1.0 (the original's head used (2, 1.3, 0.6)) and
   let the glow pass do the work. No extra blur pass needed.
5. **Transparent objects go in the transparent pass and sort by
   distance.** An opaque-pass transparent object writes depth and hides
   what is behind it; a transparent-pass object sorts back to front.
   Judge by the capture, not by the material flag.
6. **Instance uniforms are few and typed.** 16 instance uniforms, no
   samplers, no arrays. A vec3 pads to 16 bytes in a uniform buffer
   (65,536 B desktop, 16,384 B mobile). Budget them like a register
   file.
7. **Dissolve edge width 0.06, emission times 6.** The edge band that
   read as a clean burn in the original: width 0.06, edge emission
   multiplied by 6.
8. **A shader baker trades disk for first-draw time.** The original's
   baker ran 709 steps, grew the pack from 4.9 to 18.3 MB, took 19 s on
   the first bake and 4 to 12 s on later bakes. Bake when first-draw
   hitches matter more than pack size.
9. **Shader time wraps and ignores pause.** The built-in time value
   wraps at 3,600 s and keeps running while the game is paused. Drive
   time-dependent effects from your own clock if either matters.
10. **Compute is measured in milliseconds per million floats.** 1M
    floats: Metal 1.2 ms, Vulkan 1.9 to 2.4 ms. Budget compute like any
    other pass.

## Establish first

- Renderer and platform (desktop, mobile, web): uniform buffer sizes
  and first-draw costs differ.
- Which effects are needed (water, dissolve, glow, transparency).
- Whether first-draw hitches are acceptable (baker or warm-up pass).
- Target resolution for GPU measurements (1080p in the original).

## Workflow

1. **Compile headless.** Every shader compiles with no errors before any
   draw. GATE: compile log clean; 11 shaders in about 1 s is the
   original's pace.
2. **Draw windowed, measure per pass.** GPU time per pass at the target
   resolution. GATE: water standard 2.9 to 3.2 ms at 1080p (HQ 3.4 to
   3.5, LITE 3.0 to 3.1); HQ over baseline +0.35 to 0.5 ms.
3. **Check the failure modes.** Transparent sorting, instance uniform
   count, time wrap, pause behavior. GATE: each named failure mode
   checked and passing.
4. **Bake if needed.** If first-draw hitches are a problem, run the
   shader baker. GATE: first-draw time recorded before and after; pack
   size recorded.
5. **Look.** Windowed captures of each effect, contact sheet, open it.
   GATE: water reads as water, dissolve edge reads as a burn, glow
   reads as glow.

## Numbers

| Value | Measured (original's machine) | Relative to |
| --- | --- | --- |
| Headless compile, 3 renderers, 11 shaders | 1.3 s | — |
| First windowed draw | Metal 7.5 s, Mobile 5.3 s, Compatibility 1.6 s | pipeline warm-up |
| Water GPU p50 at 1080p | standard 2.9 to 3.2 ms, HQ 3.4 to 3.5, LITE 3.0 to 3.1 | — |
| HQ water over baseline | +0.35 to 0.5 ms | — |
| Uniform buffer | 65,536 B desktop, 16,384 B mobile; vec3 pads to 16 B | — |
| Instance uniforms | 16, no samplers, no arrays | — |
| Water noise | product of 2 pans, pow 1.25 | — |
| Dissolve edge | width 0.06, emission x6 | — |
| Compute, 1M floats | Metal 1.2 ms, Vulkan 1.9 to 2.4 ms | — |
| Shader baker | 709 steps, pack 4.9 to 18.3 MB, 19 s first bake, 4 to 12 s later | — |
| Shader time | wraps at 3,600 s, ignores pause | — |

## Quality gates

- **Measurable:** headless compile clean; per-pass GPU time within
  budget; instance uniform count within 16; baker before/after times
  recorded.
- **Visual:** captures of each effect opened. Look for sliding
  wallpaper (single pan), depth-write artifacts (wrong pass), and a
  dissolve edge that reads as a smear instead of a burn.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Judging shader cost by first draw | 7.5 s "shader cost" that is warm-up | compile headless, measure steady state |
| Object-space world effect | dissolve moves with the mesh | world space for world effects |
| Transparent in the opaque pass | hides what is behind it | transparent pass, back-to-front sort |
| More than 16 instance uniforms | silently dropped or error | budget them |
| Built-in time for a long session | effect jumps at 3,600 s | own clock |
| Time-driven effect while paused | keeps animating in the pause menu | own clock, paused with the game |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_shaders` Python toolkit, GDScript AgentKit code,
`Shader` / `ShaderMaterial` / `RenderingDevice` API calls, and headless
`godot` test runs. What remains is the part that transfers: the
compile-first discipline, the water recipe, the transparent-pass rule,
the instance-uniform budget, and the baker trade-off. If you later adopt
a specific engine, re-attach that engine's API to each check — the
numbers don't change.
