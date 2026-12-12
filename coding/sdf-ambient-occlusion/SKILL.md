---
name: sdf-ambient-occlusion
description: A field collection of nine ambient-occlusion routines for SDF raymarchers (Shadertoy/GLSL), plus a bonus scrambled-direction variant — with verbatim code, a four-family taxonomy (single / regular / variable / accumulation), and guidance on which to pick, how to tune each, and how each fails. Use when adding or fixing AO in a raymarched SDF shader, when crevices/corners look flat, when AO bands, burns, flickers, or costs too many map() calls, or when someone asks for Shane/IQ/XT95-style occlusion. Not for mesh SSAO/GTAO, baked vertex/texture AO, or path tracing.
---

# SDF Ambient Occlusion — a collection of routines

Distilled from Yusef28, *9 Ways to Make Ambient Occlusion (to darken all
your crevasses)* (https://www.youtube.com/watch?v=OZdgFDEg-Zs), who mined
these from other people's Shadertoys to build the collection Shane is
famous for mentioning ("I keep a collection of occlusion routines").

**All code lives in `references/ao-collection.glsl`**, transcribed from
frames of the video. This file is the judgment: which one, when, and what
breaks.

## The one idea everything is built on

If you forget every routine, remember this: **AO here is a function of the
signed-distance field sampled along the surface normal.** Take a step of
expected clear distance `h` off the surface along `n`, ask the SDF how much
clearance actually exists there (`map(p + n*h)`), and the shortfall
`h - actual` is occlusion: something nearby is eating the ambient light.
No shortfall, no darkening. Every routine in the collection is that idea
with different sampling, weighting, and remapping.

Ambient occlusion is the *lesser* darkness: hard/soft shadows handle direct
light; AO darkens corners and crevices where bounced ambient light can't
reach. Apply it to the ambient/indirect term, not the direct light.

## The taxonomy (the video's roadmap)

Classify any SDF AO routine you meet — or write — into one of four boxes.
The box predicts its cost, look, and artifacts before you read the math.

| Family | Sampling | Signature in code | Signature in the render |
|---|---|---|---|
| **Single** | One `map()` call at a fixed offset along `n` | No loop | Soft, short-range darkening; range set by the one offset |
| **Regular** | Fixed-size steps along `n`, weights decay | Loop; step += constant | Evenly-spaced "wave" bands spreading from corners if you look closely |
| **Variable** | Step size *grows* with the loop index | Step derived from `i` | Dense detail near the surface, faint wide falloff further out; bands widen as they fade |
| **Accumulation** | Multiple directions around the hemisphere, results summed/averaged | Direction is jittered/rotated per sample, path-tracing style | Smoothest, most shape-preserving gradient; can flicker if directions are noisy |

Variable stepping wins because detail near the surface matters most:
geometry far from the shading point occludes less, so spend samples near
and let steps (and bands) grow as their influence fades.

## Picking a routine

Default to **#5 Shane (variable)**. Reach elsewhere for a reason:

| # | Routine | Family | map() calls | Pick it when | Video's verdict |
|---|---|---|---|---|---|
| 1 | `experimentalAO_YX` (YX) | Single | 1 | Cheapest believable AO; teaching the core idea | "Would I use this myself? Yes" — the summary of all of them |
| 2 | `AO_GEOFF` (Geoff, "Hall of CG and AO") | Regular | 25 | You want long, strong spread and can pay for it | Darker/wider than #1, visible regular steps; math he wouldn't memorize |
| 3 | `AO_GLTRACY` (GLtracy, "Dodecahedron") | Regular | 5 | Clean minimal regular stepper; easy to tune | Simplified vs #2, more accurate-looking depth; can look burnt near corners |
| 4 | `AO_DEANTHECODER` (Deanthecoder, "Ocean Treasure") | Single | 1 | Absolute fewest lines; soft/"fluffy" look | Favorite one-liner; the gist of AO in one line |
| 5 | `AO_SHANE` (Shane) | Variable | 5 | **Default.** Best detail-per-sample | His pick of the nine — hard, accurate, elegant; uses every trick so far |
| 6 | `AO_IQ` (IQ, as tweaked by Shane) | Variable | 5 | You want #5 but subtler | Slightly softer/"fluffy" than Shane's; he'd still choose Shane's |
| 7 | `AO_EVVVVIL` (Evvvvil) | Single | 1 | Stylized hard shading, sketch/metallic vibe | Absurdly simple — raw clamped SDF value, no arithmetic; weak on box/plane, good on organic forms |
| 8 | `AO_JEYKO` (Jeyko) | Single×3 (multiplied) | 3 | Directional/"mossy" organic look; experimenting | Most interesting, least principled: mixes the normal toward a sun direction and *multiplies* three AO samples; darkens with depth/distance |
| 9 | `AO_XT95` (XT95 hemispherical) | Accumulation | `iter` | Smoothest, most contour-preserving result; spheres stay round | Potentially the best-looking, but he saw moving/flickering artifacts in his port — a dealbreaker if you can't tame them |
| B | `calcAO` (Shane, bonus) | Variable + scrambled direction | ≤8 | You want much of #9's directional richness without hemisphere machinery | "Happy medium of everything" — plausible endgame default |

## How they share their parts (read any of them fast)

Almost every multi-sample routine is the same four parts; naming them lets
you tune deliberately instead of poking constants:

1. **Step size `h`** — how far along `n` this sample probes. Constant
   (regular), `i`-derived (variable), or hashed (accumulation).
2. **Shortfall `(h - map(p + n*h))`** — the raw occlusion measurement. Note
   the SDF can never return *more* than `h` here in effect: you're `h` away
   from the surface you came from, so the term is ≥ ~0 by construction.
   Several routines still `max()`/`clamp()` it — keep that, discretized
   SDFs lie.
3. **Attenuation** — a per-sample weight that itself decays (`att *= 0.5`,
   `sca *= 0.7`, `1/pow(2.,k)`): near samples count more. This is the knob
   that trades "burnt corners" against "weak AO".
4. **Remap** — the return shaping: `1.0 - clamp(sum*strength)`, a `pow`
   curve (#1), a `smoothstep` (#4), or nothing at all (#7).

## Integration

```glsl
// map() in the video's rig returns vec2(distance, material); .x is distance.
// If your map() returns float, drop every .x in the collection.
vec3 p = ro + rd * t;            // surface hit
vec3 n = calcNormal(p);
float ao = AO_SHANE(p, n);
col *= mix(vec3(1.0), ambientColor, 1.0);   // your lighting…
col = diffuse * directLight + ambient * ao; // AO gates ambient only
```

- Give the routine the *hit point*, not a pre-offset point — the offsets
  inside assume they start on the surface. (A tiny `p + n*eps` bias to
  dodge self-intersection acne is fine and usually already in `n`.)
- AO strength lives inside each routine (`AO_STRENGTH`, `ao_scale`, the
  `1.5*` in the bonus). Tune there first; don't re-multiply blindly at the
  call site or you'll fight the clamp.

## Gotchas (each one seen in the video)

- **Banding = regular steps.** Evenly spaced waves spreading from a corner
  mean fixed step size (#2, #3). Mitigate with more/smaller steps, stronger
  attenuation decay, or switch to variable stepping (#5, #6, bonus), whose
  bands widen as they fade and read as gradient.
- **Burnt corners** = first samples weighted too hard or scale too high.
  Lower `ao_scale`/strength before adding samples.
- **Scale dependence.** Every constant (`0.5`, `0.2`, `0.7`, `maxDist`) is
  in *world units of the demo scene*. In a scene 10× larger, single-sample
  routines (#1, #4, #7) do almost nothing and multi-steppers probe too
  shallow. Rescale offsets to your scene's feature size first.
- **#7 returns raw distance, not 1-occlusion-by-construction** — it just
  happens that "clearance at 0.7 along the normal, clamped to [0,1]"
  behaves like an AO term. Don't "fix" it into the standard form; its
  harsh stylized look *is* the point.
- **#8's macro captures `p`, `n`, `sunDir` from scope** and divides by the
  step `a` (normalizing clearance by probe distance). The three samples
  multiply, so any one dark sample dominates — that's the moss.
- **#9 needs helpers the video never shows** (`hash(float)`,
  `randomHemisphereDir(vec3, float)`). `references/ao-collection.glsl`
  supplies conventional stand-ins, clearly marked as *not from the video*;
  prefer XT95's originals from his Shadertoy if exactness matters.
- **#9 flicker**: hashed directions make AO value jump frame-to-frame /
  across the surface ("artifacts moving along the spheres"). Smaller
  `maxDist`, more iterations, or stable (non-hashed) direction sets help;
  if they don't, drop to the bonus routine.
- **Bonus `calcAO` scrambles direction, not just distance**:
  `dir = normalize(nor + 0.85*sin(h*31.31 + vec3(0,2,4)))`, flipped back to
  the normal's hemisphere by `sign(dot(dir,nor))`. That flip is load-
  bearing — without it, samples tunnel into the surface. It also early-
  outs once occlusion saturates (`if(occ > 1.0/1.5) break;`).

## Verifying a routine in your scene

1. Render AO alone as grayscale (the video A/Bs every routine left/right
   against no-AO — copy that).
2. Test on two scenes: a hard box-on-plane (exposes banding, burnt corners,
   range) and something organic/rounded (exposes shape-destroying
   artifacts, where #7 shines and #9 must prove spheres stay round).
3. Orbit: flicker and swimming only show in motion.
4. Count `map()` calls against your frame budget: 25 (#2) vs 5 (#3/#5/#6)
   vs 1 (#1/#4/#7) is the whole performance story in a raymarcher.

## Provenance

Code transcribed 2026-11-22 from 1080p frames of the video (function
bodies are shown full-screen in the video; XT95's two helpers are not).
The frames themselves are kept in `references/frames/` — check them
before disputing a constant.
Routine names, authors, and source shaders are as credited on screen:
YX "experimental AO"; Geoff "Hall of CG and AO"; GLtracy "Dodecahedron";
Deanthecoder "Ocean Treasure"; Shane; IQ via a Shane shader; Evvvvil;
Jeyko; XT95 "hemispherical SDF AO"; bonus `calcAO` by Shane. Learning
path he recommends: *The Book of Shaders*
(https://thebookofshaders.com/) and Shane's commented Shadertoys
(https://www.shadertoy.com/user/Shane). He says the collection itself
will be posted to Shadertoy to play with.
