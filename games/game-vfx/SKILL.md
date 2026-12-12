---
name: game-vfx
description: Use when building visual effects in any engine: explosions, fireballs, sparks, shockwaves, smoke, projectiles, hit-stop, screen shake, glow, overdraw, particle budgets per tier, or effects that look right in the editor but cost too much on a phone. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game VFX (engine-agnostic)

Adapted from `scenario-godot-vfx` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2 with measured numbers; this
version keeps the numbers and the checks, and leaves the API calls to your
engine.

Expert level here means every effect carries its cost: particle counts
per tier, overdraw per layer, GPU time at the target resolution. The look
is judged from captures, and the budget is enforced by the numbers, not
by feel.

## Stance (the expert delta)

1. **HDR color is the glow.** An emissive head color of (2, 1.3, 0.6)
   and sparks at (2, 1.3, 0.5) read as hot without any extra pass. Keep
   colors above 1.0 where the effect should bloom.
2. **Render priority orders the layers.** Head at priority 2 over core
   at 1; an inverted Fresnel with power 4 to 5 rims the edge. Priority
   is the draw order — set it deliberately.
3. **One particle can be a shockwave.** A single particle living 0.4 to
   0.5 s, expanding and fading, reads as a shockwave. Do not spawn a
   ring of particles for it.
4. **A tunnel step is max velocity over fixed fps.** With a fixed fps of
   30, the step is v_max / 30. Size the tunnel from the fastest thing
   that can enter it.
5. **Collision size has a floor.** The default collision base size is
   0.01 m. Below that, particles pass through thin geometry.
6. **Overdraw is measured per layer, in linear luma.** 0.070 linear
   luma per layer on high-end and mobile; 36.6 / 255 raw on the
   compatibility renderer. An explosion peaks at 4.9 to 5.9 layers on
   high-end at 0.6 s, 2.3 to 3.3 on low.
7. **Particle budgets are per tier.** Explosion and fireball counts:
   high 208 / 57, mobile 48 / 35, low 34 / 22. Budget by tier, not by
   effect.
8. **Hit-stop is a time scale, not a pause.** 0.05 time scale for 0.08 s
   reads as impact without freezing the game. Longer reads as a bug.
9. **Shake is trauma times distance, decaying.** 0.30 times 0.22 m at
   trauma 1, decaying at 1.8 per second. Trauma accumulates; decay
   clears it.
10. **Smoke is a mid gray, brighter on compatibility.** About 0.06
    linear mid gray on high-end, times 3.6 on the compatibility
    renderer. Match the ramp to the renderer.

## Establish first

- Target hardware and tiers (high, mobile, low) and their particle
  budgets.
- Target resolution for GPU measurements (1280x720 in the original).
- Which effects are needed (explosion, fireball, smoke, shockwave,
  projectile).
- Whether hit-stop and shake are in scope.

## Workflow

1. **Build one effect at a time.** Particle counts per tier, colors in
   HDR, priorities set. GATE: counts match the tier budget; colors
   above 1.0 where the effect should bloom.
2. **Measure overdraw.** Per layer, in linear luma. GATE: under 0.070
   per layer on high-end and mobile; explosion peak within 4.9 to 5.9
   layers on high-end.
3. **Measure GPU time.** At the target resolution, stage alone and six
   looping explosions. GATE: stage alone 1.0 to 2.3 ms at 1280x720;
   six explosions high 3.4 to 4.0 ms, mobile tier 2.1 to 2.7, low
   1.2 ms.
4. **Tune feel.** Hit-stop 0.05 for 0.08 s; shake 0.30 x 0.22 m at
   trauma 1, decay 1.8/s. GATE: impact reads in the capture; no freeze.
5. **Look.** Windowed captures of each effect, contact sheet, open it.
   GATE: explosion reads as an explosion, smoke reads as smoke, the
   projectile reads at 12 m in 0.867 s.

## Numbers

| Value | Measured (original's machine) | Relative to |
| --- | --- | --- |
| Head HDR color | (2, 1.3, 0.6) | — |
| Sparks color | (2, 1.3, 0.5), lifetime 0.3 s | — |
| Head render priority | 2 over core's 1 | — |
| Inverted Fresnel power | 4 to 5 | — |
| Shockwave | 1 particle, 0.4 to 0.5 s | — |
| Tunnel step | v_max / fixed_fps, fixed_fps 30 default | — |
| Collision base size | 0.01 m default | — |
| Overdraw per layer | 0.070 linear luma (high-end / mobile); 36.6 / 255 raw (compatibility) | — |
| Explosion p99 layers at 0.6 s peak | high 4.9 to 5.9, low 2.3 to 3.3 | — |
| GPU p95 at 1280x720, stage alone | 1.0 to 2.3 ms | — |
| Six looping explosions | high 3.4 to 4.0 ms, mobile tier 2.1 to 2.7, low 1.2 ms | — |
| Particle counts, explosion / fireball | high 208 / 57, mobile 48 / 35, low 34 / 22 | — |
| Hit-stop | 0.05 time scale for 0.08 s | — |
| Shake | 0.30 x 0.22 m at trauma 1, decay 1.8/s | — |
| Smoke ramp | about 0.06 linear mid gray (high-end), x3.6 on compatibility | — |
| Projectile | 12 m at 14 m/s = 0.867 s, frame 52 | — |

## Quality gates

- **Measurable:** particle counts within the tier budget; overdraw per
  layer within 0.070 linear luma; GPU time within budget at the target
  resolution.
- **Visual:** captures of each effect opened. Look for a shockwave that
  reads as a ring of dots, smoke that reads black or white instead of
  gray, and a projectile that arrives too fast or too slow.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Colors clamped to 1.0 | no glow, flat explosion | HDR colors above 1.0 |
| A ring of particles for a shockwave | costs a dozen particles for one effect | one particle, 0.4 to 0.5 s |
| No per-tier budget | a phone runs the high-end counts | budget by tier |
| Hit-stop as a full pause | reads as a freeze, not an impact | 0.05 time scale for 0.08 s |
| Smoke matched across renderers | wrong gray on compatibility | x3.6 ramp on compatibility |
| Collision size below 0.01 m | particles pass through thin geometry | keep at or above the floor |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_vfx` Python toolkit, GDScript AgentKit code,
`GPUParticles3D` / `ParticleProcessMaterial` API calls, and headless
`godot` test runs. What remains is the part that transfers: the HDR
color rule, the per-tier particle budgets, the overdraw numbers, and
the hit-stop and shake values. If you later adopt a specific engine,
re-attach that engine's API to each check — the numbers don't change.
