# Raylib GLSL lighting recipes

Working fragments for the rules in `../SKILL.md`. Coordinates are +Y up,
right-handed (Raylib and glTF). Two dialects matter here: desktop GLSL
330 and WebGL 1.0 (`#version 100`) for Emscripten builds; the math is
identical, only the declarations change.

## Half-Lambert sun (stylized wrap light)

Plain Lambert (`max(dot(N, L), 0)`) gives a hard terminator that reads
harsh on low-poly stylized models. The half-Lambert wrap softens it while
keeping cast-shadow direction readable:

```glsl
// 330
float wrap = dot(normal, sunDir) * 0.5 + 0.5;
vec3 sun = sunColor * wrap * wrap * shadowFactor;
```

Square the wrap to keep some contrast; a bare wrap washes modelling out.
Shadow factor comes from the shadow map/depth pass as usual — wrap light
is not a substitute for cast shadows, it only softens the diffuse
terminator.

## Point lights with a budget

```glsl
#define MAX_POINT_LIGHTS 16
uniform vec3 lightPos[MAX_POINT_LIGHTS];
uniform vec3 lightColor[MAX_POINT_LIGHTS];
uniform float lightRadius[MAX_POINT_LIGHTS];
uniform int lightCount;

vec3 pointLight(vec3 P, vec3 N) {
    vec3 sum = vec3(0.0);
    for (int i = 0; i < lightCount; i++) {
        vec3 toLight = lightPos[i] - P;
        float d = length(toLight);
        float falloff = clamp(1.0 - d / lightRadius[i], 0.0, 1.0);
        falloff *= falloff;
        float ndl = max(dot(N, toLight / max(d, 1e-4)), 0.0);
        sum += lightColor[i] * ndl * falloff;
    }
    return sum;
}
```

Budget discipline: sort candidate lights by importance (distance and
gameplay weight) on the CPU each frame, and fade a light's colour toward
zero across the last 20% of its *selection* range so crossing the cap
never pops. The per-light distance falloff above handles the spatial
fade; the selection fade handles the count cap. Both are needed.

WebGL 1.0: loop bounds must be constant expressions in some drivers —
loop to `MAX_POINT_LIGHTS` and `if (i >= lightCount) break;` is not
portable everywhere; multiply by a per-light enable factor instead, or
unroll with a fixed count and zero-colour padding lights.

## Exposure anchor and tone mapping

Do exposure as one uniform multiplier before the tone curve, so
`lighting_measure.py` anchor deltas map to a single knob:

```glsl
uniform float exposure; // 1.0 = authored
vec3 aces(vec3 x) {
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14),
                 0.0, 1.0);
}
vec3 color = aces(litColor * exposure);
```

Calibrate `exposure` so the anchor patch (sunlit ground / key surface)
lands at its target; then check the lit:shadow stop delta. If the anchor
is right and the stops are wrong, the problem is fill ratio (ambient vs
sun), not exposure — separate knobs, separate fixes.

## Ambient fill that preserves modelling

Hemisphere ambient (sky colour from above, ground colour from below) at
low intensity keeps shadow sides readable without flattening:

```glsl
vec3 ambient = mix(groundColor, skyColor, normal.y * 0.5 + 0.5)
             * ambientIntensity;
```

Raise `ambientIntensity` only until the crushed-shadow fraction passes;
every step beyond that costs contrast the stop check will flag.

## Day/night cycle shape

Drive sun elevation, sun colour, ambient, and exposure from one
normalized time-of-day curve (a small LUT texture or piecewise uniforms),
not from independent lerps that can disagree. Keep a night floor: clamp
the curve so ambient + moonlight anchor never drops below the readable
minimum measured on the darkest shot in the canonical set. Dawn/dusk
warmth comes from sun colour; if dawn blows out, the exposure segment of
the curve is wrong, not the sun colour.

## Per-game uniform tables

Knobs that actually exist in the three games' shaders — calibrate
against these names, not generic ones:

| Game | Shader | Uniforms / constants |
|---|---|---|
| Cartographer | `lighting.fs` | `lightDir`, `lightColor`, `ambient`, `lightWrap`, `useSplatMap`, `useTerrainNormalMap`, `useSplatSdf`, `useGroundLitter`, `terrainRock`, `terrainSurface`, `normalDetail`, `reliefDetail`, `MAX_POINT_LIGHTS` 16, `ps1Mode`, `hdrMode`, `timeOfDay`, `mossNoise`, `canopyUnderside`, `barkTone`, `underwaterParams`, `groundMist`; `sampleTerrainColormap()` = 2-octave world-space domain warp + 9-tap Gaussian |
| Cartographer | `world_composite.fs` | `paletteLut`, `toneMap`, `useLut`, `useBloom`, `useDither`, `brightnessGamma`, `quantize`, `nightDither`, `useFog`, `fogColor`, `fogOpacity`, `distanceHaze`, `fogHeightM`, `aerialBlue`, `underwaterMurk`, `u_crt_smear` |
| PharmaSea | `lighting.fs` + `lighting_runtime.cpp` | `lightType` (0 dir, 1 point), `lightDir`, `lightPos`, `lightColor`, `ambientColor`, `sunDiffuseIntensity`, `sunSpecIntensity`, `pointDiffuseIntensity`, `shininess`, `useHalfLambert`, `roofRects[8]`, `lightRects[8]`, `lightsPerBuilding` 8, `pointLightsPosRadius[64]`, `pointLightsColor[64]` |
| PharmaSea | `post_processing.fs` | 5x5 bloom, `SATURATION_FACTOR` 1.1, colorblind filter stub |
| Mailboy | `VhsFilter` (`src/render.h`) | `uTime`, `uAlive`, `uSax`, `uBeat`, `uLines`, chromatic aberration, saturation `1.12 + 0.18*uSax`, contrast 1.05, scanlines, vignette; render target 480x270 |

PharmaSea `Phase1LightingTuning` baseline: ambient {0.22, 0.23,
0.27}, light_type 1, sun_pos {0, 40, 0}, sun_color {1.0, 0.98, 0.92},
sun_diffuse_intensity 0.45, sun_spec_intensity 0.05,
point_diffuse_intensity 0.85, use_half_lambert true. Treat these as
the calibration starting point `lighting_measure.py` verifies, not as
taste to re-derive per scene.

## Colour space notes

- Author albedo in sRGB textures; decode to linear in shader
  (`pow(c, vec3(2.2))` approximation or an sRGB8 texture format) before
  lighting math, and encode once at the end. Double-decoding is the most
  common cause of "everything is washed out / too dark" that no gain can
  fix cleanly.
- Gains from `colour_gain_match.py` are linear multipliers: apply them
  to the linear albedo (or bake into the texture in linear space), not
  as sRGB byte multipliers.
