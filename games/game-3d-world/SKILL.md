---
name: game-3d-world
description: Use when building 3D levels and worlds in any engine: third-person or FPS controller, player stuck on stairs, camera clipping through walls, graybox/blockout, grid kits, terrain (heightmap, regions, textures, painting), scattering trees, streaming a big world, procedural meshes, physics settings, or importing GLB/glTF models (scale, pivot, facing, collision, LODs). Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# 3D World (engine-agnostic)

Adapted from `scenario-godot-3d-world` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2 with measured numbers; this
version keeps the numbers and the checks, and leaves the API calls to your
engine.

## Stance (the expert delta)

1. **Zero the vertical before normalizing the camera-relative direction.**
   Otherwise looking down slows the walk. With the order right, the
   controller kept 6.00 m/s at −60 degrees of pitch.
2. **A character controller needs a stairs module, and the step height must
   come from the tread.** Snap up with a motion test and check the tread
   with a ray, because the capsule touches the leading edge. A stock
   r 0.35 capsule stops at 0.18 m steps. Taking the height from the
   capsule's travel let it climb 0.6 m over a 0.45 m limit; the tread ray
   fixed it.
3. **Guard the snap-down with a floor-below ray.** Without it, every ledge
   walk-off snaps down. The guard does not fix steep stairs: keep the rise
   at or under about 0.25 m for smooth descents.
4. **Graybox in constructive geometry, then bake it; never animate it.**
   Static constructive geometry costs about what modeled geometry costs,
   moving it is slow, and the cost follows the operand (a 128-segment
   sphere cut cost 1,000 times a box cut per move). It needs closed meshes:
   an open operand is silently ignored, with no error.
5. **Prefer simple collision for props.** Hand shapes for props; triangle
   mesh only for static level geometry, box or convex for props and
   anything dynamic, and no collision at all for reference geometry.
6. **Post-import scripts work outside the scene tree.** Set owners, use
   local transforms, reparent without keeping global position; set
   collision layers in the script so they cannot be forgotten. An unowned
   node is not saved, a global transform outside the tree returns
   identity, and a default reparent zeroes the position.
7. **Spring arm with a sphere and the player excluded.** Sphere r 0.3, a
   top-level pivot, the player excluded from the arm's collision. The arm
   stops one radius before a wall.
8. **AI-generated GLBs are normalized placeholders until a manifest says
   otherwise.** They typically arrive unit-boxed, pivot centered,
   double-sided, metallic 1.0, 4K maps, 15k to 1M triangles. Remesh to 6k
   to 8k triangles first. Size, pivot, facing, collision and budget come
   from a manifest the import script applies.
9. **Terrain: check the region layout, prepare the textures, save binary.**
   Badly placed regions multiply memory: a 1,024 m terrain centered on
   the origin takes 16 regions of 256 or 4 of 512 (1.05 km² allocated),
   but 4 of 1,024 (4.19 km²). Textures seamless, square, power of two,
   equal sizes, channel-packed (albedo plus height, normal plus
   roughness), one compression for all. Save terrain data binary, since
   text loads slowly.
10. **Hand over runnable code, and label measurements.** A plan for someone
    without your tooling gives the engine code the helper runs, not only
    tool calls. Numbers measured here are effect sizes on one machine: say
    so, and re-measure on the target.

Disagreements: capsule or cylinder for the character — capsule for ledge
tolerance, cylinder for clean wall-run and slide normals. Kinematic
controller or full rigid body — rigid body only when the player must be a
simulated object.

## Establish first

| Input | Why it changes the plan | Default |
| --- | --- | --- |
| Camera | spring arm or head pivot | third-person, spring 4.5 m |
| Character size | capsule sets door, step and corridor sizes | r 0.35, h 1.8, step 0.45 |
| Level type | grid kit, terrain or stock heightmap | blockout then kit |
| World size | precision and streaming | single precision (float32 step 0.12 mm at 1 km, 1 mm at 8 km); stream when the profiled worst view or load time misses budget, not at a fixed size |
| Asset source | DCC suffixes or an AI GLB manifest | AI GLB + manifest |
| Targets | renderer, budgets, compression | desktop high-end renderer; web and mobile compatibility renderer |
| Physics engine | default per engine version | the engine's modern default, checked by the gate |

## Workflow

1. **Physics gate.** Prove the engine with a probe: a ray on a concave
   shape returns the face index the engine promises. Name the layers.
   GATE: engine confirmed, no flags.
2. **Player.** Build the controller, then run a controller suite at a
   fixed 60 fps. GATE: speed at move speed, same speed looking down, jump
   apex within 0.1 m of v²/2g, stairs to max step height and a refusal
   above, no snap at the ledge, 40-degree ramp yes and 50 no, arm shorter
   at the wall.
3. **Blockout.** Validate the layout offline, then build the village and
   test doors. GATE: every door walkable by the real capsule (0.70 m
   blocks, 0.72 m passes for r 0.35; the offline rule asks 1.00 m as
   margin), baked triangles equal constructive-geometry triangles,
   capture reads as intended.
4. **Kit.** Build the kit and the grid, test the stairs. Materials go on
   the mesh surfaces and each item holds one static body and one
   navigation region. Set the lightmap texel size before building the
   library and keep navmesh cell size equal to the map's 0.25. GATE: a ray
   hit on every used cell, and the player climbs each stairs item (a 3 m
   story needs 8 steps; 6 blocked).
5. **Terrain.** Small worlds: a chunked mesh plus one heightmap collision
   shape, then a collision check. Sculpted or painted worlds: terrain
   system with region-aligned placement. Painting is a human step: base
   paint on large consistent areas, then spray, never spray over
   auto-shader areas. GATE: collision within 0.1 m at 400 rays, region
   count and size recorded, binary data, capture opened.
6. **Scatter.** Always in a windowed run. GATE: every instance grounded,
   a buffer per tile in the scene, rejections counted, close capture
   checked.
7. **Props from GLB.** Get stats and flags offline, then ingest (LOD
   setup, shadow meshes, light baking, textures retuned to VRAM at 2048),
   then audit props and probe LODs. Asset front is +Z; a look-at that
   turns +Z to the target. Exports are triangulated, transforms applied,
   rig in rest pose. GATE: manifest heights, base at y 0, backface culling
   on, budget flags understood, lineup capture next to a 1.8 m reference,
   facing checked.
8. **Streaming.** Unload radius greater than load radius, tested windowed
   by walking the world. GATE: 0 requests pacing on a border, every cell
   unloaded and the node count back to baseline at the end, worst frame
   within budget.
9. **Audit and profile.** GATE: no leftover constructive geometry, no
   headless-instanced meshes without buffers, no unnamed layers; GPU ms
   and draw calls recorded. Windowed frame time is capped at the display
   refresh, so judge GPU and CPU ms.

## Numbers

| Value | Measured or source | Relative to |
| --- | --- | --- |
| Controller defaults | speed 6, accel 40, air 8, jump 5.5 m/s, fall cap 30 | kit defaults, standard controller shape |
| Stairs module | climbs 0.45, refuses 0.6; descent airborne 0 / 8 / 49 of 120 frames at 0.10 / 0.25 / 0.45 rise | tread 0.35, 6 m/s |
| Floor-below ray | 1.5x max step | 0.75 for 0.5 |
| Heightmap shape error | max 0.058 m, mean 0.004 m | bilinear, 1 m and 2 m spacing |
| Scatter | 1,931 trees from 6,000 rays in 11.7 ms | 30-degree slope, 2 m clearance |
| AI GLB textures | 19.6 MB lossless to 2.8 MB compressed per 4K map | size limit 2048, mipmaps |
| LODs at 1080p | lighthouse 986,642 tris at 30 m, 61,616 at 300 m | LOD threshold 1.0 |
| Streaming | 69 loads in 240 frames without hysteresis, 0 with | border pacing, 64 m cells |
| Water z-fighting, plane 1 mm below | compatibility renderer: 1.7% of pixels at near 0.05, 0% at near 0.25; high-end renderer: 0% at both | near plane 0.25 recommended |

## Quality gates

- The physics engine is proven by the probe, not read from settings.
  Layers are named.
- Every walkable surface has collision: ray tests on every grid cell,
  house floor and terrain sample.
- The controller suite passes for the project's real step and door sizes.
- No constructive geometry in shipped scenes, no scaled collision shapes
  (heightmap spacing excepted), no double-sided closed meshes.
- Instanced-mesh scenes written by windowed runs; the audit finds a
  buffer.
- Props at manifest size, base at y 0, simple collision, textures at
  2048 or less in VRAM, LOD0 within budget (LODs never reduce LOD0).
- Terrain data binary, regions counted, textures to the rules in stance 9.
- Captures opened: village, kit, island close-up, terrain, props lineup,
  stairs.

## Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Step height from the capsule travel | climbs steps above the limit | ray onto the tread |
| No floor-below ray | snaps down every ledge | ray of 1.5x step first |
| Scatter run headless | instances vanish after reload; no buffer | windowed run |
| Heightmap update with the wrong range | 10 m becomes 19,000 m | pixels read 0..1: use (0, 1) |
| 8-bit noise for heights | terracing | float loop or a float image |
| Terrain before the camera | "cannot find the active camera" | camera first |
| Region size above the terrain, origin-centered | 4x the memory | 256 or 512, or align to the region grid |
| One grid map for floors and walls | the wall replaces the floor | a second grid map |
| Reparent in post-import | children jump to the origin | reparent without keeping global position |
| Suffixed names colliding after stripping | duplicate generated names | unique base names |
| Trusting LODs for a 1M-triangle GLB | 986k triangles at 30 m | decimate before import |
| Coplanar water and ground | flicker on the compatibility renderer | near plane 0.25, or offset the water |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_world` Python toolkit, GDScript AgentKit jobs,
`CharacterBody3D` / `CSG` / `GridMap` / `Terrain3D` API calls, Jolt
probe specifics, and headless `godot` commands. What remains is the part
that transfers: the controller numbers, the stairs/spring-arm rules, the
blockout and terrain discipline, the import manifest practice, and the
gates. If you later adopt a specific engine, re-attach that engine's API
to each check — the numbers don't change.
