---
name: game-gameplay
description: Use when building gameplay systems in any engine: enemy AI that patrols, chases and attacks, state machines, behavior trees, navmesh pathfinding and avoidance for 100 to 1000 enemies, agents stacking up or empty paths, hitbox and hurtbox combat, fast projectiles passing through walls, save and load, inventory, quests, dialogue, input remapping, procedural dungeons, or measuring agent counts and frame time. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Gameplay (engine-agnostic)

Adapted from `scenario-godot-gameplay` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2 with measured numbers; this
version keeps the numbers and the checks, and leaves the API calls to your
engine.

At expert level, gameplay systems are small contracts that can be tested
without a scene: pure decision functions, data assets for data, groups for
discovery. Their cost is measured at the agent count the game needs before
anyone argues about it. The core stance: build the rule as data, run it at
a fixed 60 fps, then look at one capture.

## Stance (the expert delta)

1. **Benchmark at a fixed 60 fps, never plain headless.** A headless
   frame sleeps ~6.9 ms and runs fewer physics ticks than frames.
   Performance monitors refresh about once per second and read 0 under
   fixed fps. Measure wall milliseconds per frame, median of 3, and
   compare A/B pairs from the same run.
2. **The crowd is not the bottleneck the baseline thinks.** 200
   character-body enemies with navmesh avoidance cost about 2 ms per
   frame. Cost is linear to 800 agents (7.3 ms), and avoidance itself is
   within noise at 200. Tuning neighbor counts or the repath interval
   gave no measurable gain. What avoidance buys is correctness: 0
   overlapping pairs against 3108 without it. Go to server-side agents
   plus one instanced mesh (0.26 ms for 200) only when the agents need
   no nodes.
3. **Wait for the mesh you assigned, not for "the map".** The docs say
   wait one physics frame. Live, the first sync took 3. After a rebake
   the map id moved while the region still served the old polygons. Read
   the region iteration id before assigning, wait for it to move, then
   one more map sync.
4. **Bake from a group of static colliders.** A navmesh that parses both
   meshes and colliders from the region's children lets an NPC under the
   region carve a 3 m hole. Bake only from the static-collider group.
5. **Pick the AI tier by the deciding condition.** Use an enum brain for
   crowds and a node state machine for a hero or player character. Use a
   behavior tree when designers author behavior, and goal-oriented action
   planning only when many generic actions recombine. Budget thinking:
   5 Hz with 40 enemies per tick cost 0.07 ms over no AI; every enemy
   every tick cost 0.45 ms.
6. **Hitboxes mask, hurtboxes layer, one hit log per swing.** New areas
   start on layer 1 and mask 1 and hit their own owner.
7. **Fast bullets are data, or bodies with continuous collision
   detection.** Without CCD, 6 of 8 balls went through a 0.1 m wall even
   at 30 m/s. A physics engine clamps speed (500 m/s in the original).
   Ray-swept data bullets drawn by one instanced mesh cost 0.35 ms per
   1000, against 1.05 ms for pooled rigid bodies with CCD.
8. **A save file is code.** A script sub-resource runs on load. Scan
   before loading, load ignoring the cache, version and migrate, validate
   values instead of encrypting.

## The navigation-agent contract (measured)

- **Avoidance needs a target position.** With avoidance on and no target,
  safe velocity stayed 0 for 30 ticks; with a target it returned the
  full 3 m/s.
- **Avoidance never feeds pathfinding.** Agents are circles with no
  navmesh or physics knowledge, so walls still come from the path.
- **One next-path-position query per physics frame, and none after the
  end.** Once navigation is finished it still returns the last point
  (0.93 m away here): stop steering there, or the agent creeps.
- **Path desired distance must exceed one tick of travel and the navmesh
  float above the floor (about 0.3 m).** At 25 m/s (0.42 m per tick)
  with 0.1, the agent reversed on 1782 of 1800 ticks and never arrived;
  at 1.0 it arrived in 182 ticks. With 0.1 and the feet measured at floor
  height, it never left the first path point.
- **Defaults:** avoidance time horizons 1.0 s for agents, 0.0 for
  obstacles. Lower the horizon if agents slow down too early. Too few
  max neighbors and avoidance is ignored.

## Establish first

| Input | Why it changes the plan | Default |
| --- | --- | --- |
| Agent count on screen | nodes vs server agents, think budget | 200 |
| Frame budget for gameplay | the gate for every benchmark | a quarter of 16.67 ms (4.2 ms) at 60 fps |
| 2D or 3D | nav agent type, area type | 3D |
| Who authors behavior | code (FSM, enum) vs designers (behavior tree) | code |
| Save trust | own files only vs shared or modded saves | shared: scan or JSON |
| Platform | input devices, CPU budget | desktop, keyboard and mouse plus pad |

## Workflow

1. **Set up the project.** Give each project copy its own user-data
   folder. GATE: project file has the intended physics engine and
   renderer; script check reports 0 parse errors.
2. **Level navigation.** Static geometry goes in a nav-source group.
   Build the mesh, bake, then wait for the bake to apply. GATE: paths
   between sample points are non-empty with 0 obstacle crossings; the
   polygon count is above 0; no hole at NPC spawns.
3. **Movement and the crowd.** Enable avoidance; the computed velocity
   drives movement; repath is throttled; steering is horizontal only.
   Benchmark the crowd at 50, 200 and 800 agents. GATE: 0 overlapping
   pairs; scaling exponent under 1.3; the median at the target count
   fits the gameplay budget; the orphan count is flat. Then a windowed
   capture of the crowd, opened.
4. **AI.** Write the brain as a pure decide(state, percept) function
   with hysteresis. Perception is cheap first (distance, cone, one ray,
   stale-hit check). The manager thinks at about 5 Hz with a per-tick
   cap. Far enemies think less: key the tiers on squared distance,
   because an on-screen check stays false headless and a benchmark would
   put everyone in the far tier. The node state machine is for the hero;
   a behavior tree if designers author. GATE: the transition table is
   green; the hero scenario history matches the expected sequence
   (patrol, chase, attack, chase, search, patrol); the think-cost A/B
   is measured.
5. **Combat.** Name the layers (world, player, enemy, player hurtbox,
   enemy hurtbox, projectile). Hitbox and hurtbox come from the kit.
   Bullets go through a bullet pool; bouncing objects are rigid bodies
   with CCD. GATE: a shared-log swing scores 1 hit; same faction 0; the
   tunnelling test reads 0 of 8 at the top speed; bullets on their own
   layer.
6. **Persistence.** Typed save data with a version and a migrate
   function, atomic writes, checked loads; inventories duplicated per
   holder. GATE: round trip equal; every old fixture loads; the hostile
   fixture is refused; the cache test passes.
7. **Dialogue and quests.** Dialogue files; quest order is turn in, then
   continue, then offer. GATE: the import compiles every file with 0
   errors; no missing cue; a headless walk reaches each branch and
   mutates state.
8. **Input.** Physical-key actions; gameplay input in the unhandled-
   input handler; remaps saved to a config file. GATE: synthetic press
   and just-pressed tests pass; the stop panel consumes a pushed click;
   the remap survives a reload.
9. **Procedural content.** Seeded data first, validators, then geometry,
   bake and path. GATE: 1000 seeds with 0 validator failures; the same
   seed gives the same hash; a path from start to boss exists; the top
   capture is opened.
10. **Wrap up.** Run the live test suite and copy the evidence. Score
    against a critique rubric.

## Numbers

| Value | Measured | Relative to |
| --- | --- | --- |
| 200 bodies with avoidance | 1.98 ms per frame, 0 overlaps | fixed fps 60, 60 m arena with 14 obstacles |
| Scaling with avoidance | 50 agents: 1.07 ms, 200: 2.00, 800: 7.31 (about 9 µs per agent) | same |
| 200 server agents plus instanced mesh | 0.26 ms | same |
| Think cost, 200 enemies | budget 0.40 ms, every tick 0.78, none 0.33 | 5 Hz, 40 per tick |
| First navmesh sync | 3 physics frames; rebake applied after 2 to 16 | async iterations on (default) |
| Bake | 5 ms, 180 polygons | 60 m arena, cell 0.25 |
| 1000 bullets | data 0.35 ms; rigid body with CCD 1.05; without CCD 1.00 (45% miss walls) | 60 m/s, 2 s life |
| Speed clamp | 500 m/s | physics engine limit |
| Dungeon generate plus validate | 88 µs median, 1000 of 1000 valid | 14-room main path, 4 branches |
| Navigation agent defaults | radius 0.5, max neighbors 10, neighbor distance 50, max speed 10, avoidance off | engine defaults |

## Quality gates

- Measurable: crowd metrics (overlapping pairs, min pair distance,
  stuck, fell through the floor); scaling verdict; budget share; tests
  green after one deliberate red; script check with 0 parse errors;
  validators on 1000 seeds; save fixtures; the dialogue compile.
- Visual: windowed captures with image checks and a contact sheet of
  1600 px or less, opened and looked at. Look for crowd spacing round
  the player, no agents inside obstacles, and the dungeon path from
  start to boss.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Benchmarking plain headless | about 7 ms per "frame" whatever the load | fixed 60 fps |
| Path queried right after assigning the mesh | empty path, agents idle at spawn | wait for the bake to apply |
| Default bake with NPCs inside | holes round spawn points | group plus static colliders |
| Avoidance off "for speed" | 3108 overlapping pairs, enemies merge | avoidance on: it costs little at 200 |
| Vision as one detection volume per enemy | broadphase churn | distance, cone, one ray |
| Trusting a ray hit on a teleported body | enemy "sees" through a wall | stale-hit distance check |
| Hit areas on layer 1 and mask 1 | self-hits, triple damage | mask or layer only; one hit log |
| Disabling monitoring inside an area signal | "function blocked during in/out signal" | defer the change |
| Bullet bodies on the default layer | 1000 bodies collide: 110 to 170 ms per frame | own layer, mask world and targets |
| No CCD on fast bodies | bullets pass walls at 30 m/s | continuous collision detection or ray-swept data |
| Loading a downloaded definition file | its script runs | checked load or JSON |
| Default load after re-saving | old values come back | load ignoring the cache |
| Shared inventory asset on every chest | one chest's loot shows in all | duplicate per holder |
| Always-succeeding first child in a selector | the attack branch never runs | gate first, probability or always-fail node |
| Logical keycodes in actions | WASD breaks on AZERTY | physical keycodes |
| Teleport with physics interpolation on | the body is drawn sliding across the jump | reset physics interpolation after the move |
| Freeing a global autoload | no crash; every later access is a "previously freed" error | never free one; reset its state instead |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_gameplay` Python toolkit, GDScript AgentKit code
(nav tools, crowd bench, state machine, bullet pool, save I/O, dungeon
gen), `NavigationAgent3D` / `CharacterBody3D` / `RigidBody3D` API calls,
LimboAI and Dialogue Manager add-ons, and headless `godot` test runs.
What remains is the part that transfers: the AI-tier choice, the
navigation contract, the crowd scaling numbers, the hitbox discipline,
the fast-bullet rule, and the save-safety rule. If you later adopt a
specific engine, re-attach that engine's API to each check — the numbers
don't change.
