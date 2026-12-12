---
name: game-architecture
description: Use when structuring game code in any engine: folders, scenes and nodes, signals or an event bus, data-driven item definitions, components (health, hitbox, hurtbox), an inventory, save and load, input mapping and key rebinding for keyboard, mouse and gamepad, static typing and style; or when code is spaghetti, a folder scan breaks in the export, a save loads wrong, the gamepad does nothing, or an initialization order bug leaves something null. Engine-agnostic: principles, patterns, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Architecture (engine-agnostic)

Adapted from `scenario-godot-architecture` (Scenario Labs, MIT) — the
expert knowledge distilled out of its Godot-specific implementation. The
Godot original proves each claim live in Godot 4.7.2 with measured
numbers; this version keeps the numbers and the checks, and leaves the API
calls to your engine.

Expert architecture means scenes that run alone, data in definition
assets, behavior in small components, and every boundary (save file,
input, export) proven by a test.

## Stance (the expert delta)

1. **Every scene runs alone; the owner injects.** A scene that reaches up
   to a parent or the root is coupled to one tree. Use "call down, signal
   up, event out". An event bus holds signals and no state. State is
   owned high in the tree and injected downward, because initialization
   runs children first. Audit by instantiating each scene alone and
   flagging errors, unresolved paths and empty required fields.
2. **Definitions are data assets; per-instance state is not.** Keep item
   databases in typed custom definition assets, not dictionaries: no id
   typos, and paths follow file moves. A loaded definition asset is one
   shared instance: a change through one reference is seen by the next
   load, so treat definitions as read-only. Stacks, health and cooldowns
   go in plain objects or nodes. For a per-instance copy (durability,
   rolled stats) duplicate shallow when the asset is flat, and deep-
   duplicate when it holds external sub-assets: a shallow duplicate kept
   those shared (verified). One definition class per file, and a default
   for every constructor parameter: an inner-class definition reloaded
   its field as null, and a constructor without a default lost its
   fields.
3. **Never list folders at runtime; build a registry at edit time.**
   Folder scans work in the editor and break in exports: in an exported
   pack, a directory scan returned only remapped files (a naive scan
   loaded 0 of 3), while the edit-time catalog found all 3. The pack is
   case-sensitive: a wrong-case path loaded on a case-insensitive OS with
   only a warning and did not exist in the pack, so name every file and
   folder in lowercase snake_case. An ignore file hides a folder from the
   importer, not from loading: an ignored vector file failed with "no
   loader found", while a text definition still loaded.
4. **A save file is data, never code.** Verified: a definition file
   written to user storage with an embedded script ran that script on
   load; a generic deserializer built a node from object text. Use a JSON
   envelope (`format`, `version`, `data`) with a native-type-aware
   decoder. It keeps int, string-name and vector types, while plain JSON
   returns 3 as 3.0. It refuses objects: it logs an error and writes
   null. Write atomically (`.tmp`, `.bak`, rename) and migrate by
   version. Plan saving from the start.
5. **Stable roots, one level entry point, spawns under a stable parent.**
   A main coordinator owns fixed containers, and the level exposes spawn
   markers and never owns the player. Projectiles go under an entity or
   effect root, because freeing a tower freed its children. Change levels
   at idle time: changing level inside a collision callback logs an
   error; defer it. Check the level type before using it: a wrong type
   gave null and leaked the instance after the old level was gone, so
   check the type first and free it on refusal.
6. **Input is one table, written by a tool.** One input-action table feeds
   the setup that writes the project's input section. Every event uses
   the "any device" id. Verified: a joypad event built in code defaults
   to device 0 and does not match pad 1. Bind keys by physical keycode.
   Store runtime rebinds as plain JSON in user storage, never as input
   event resources.
7. **Static typing is a gate, not a style.** Typing warnings are off by
   default; set them to error on a clean copy. Typed code is faster, but
   less than the 116% some claim (measured 1.50x on a 2000-element sort;
   built-ins like sort showed 1.00x — typing does not help built-ins).
   Cast policy: a silent cast returns null, while a typed assignment
   fails loudly and aborts the function. Use a type check and a typed
   local, or the typed assignment where a wrong type is a bug; keep the
   silent cast for a null you handle. An inferred node variable is the
   plain base type, and the gate rejects member access on it: declare the
   concrete type. Use typed math helpers: a typed clamp ran 1.70x to
   1.74x faster than the untyped one over 1M calls.
8. **Flip the sprite, not the body.** Verified in 2D: shapes followed the
   mirror, but the movement code rewrote a scale of (−1, 1) as rotation
   180 and scale.y −1, so per-frame scale.x = −1 flipped the body every
   frame. Use the sprite's flip flag and mirror the marker positions.
9. **A preload is a strong reference held by the script.** Verified: a
   preloaded definition was cached as soon as its holder script loaded,
   with no instance, and stayed cached after the probe dropped the
   script; a load in initialization was released when its node was
   freed. A permanent node preloading menu > cutscene > level keeps the
   chain alive: preload small pieces next to their user, load levels and
   menus on demand.

## Also from the sources (short rules)

| Rule | Checked here |
| --- | --- |
| Open sets talk by duck typing: `has_method("take_damage")`, groups as classifiers, broadcast calls. Your own components use a type check. | broadcast reached a grandchild |
| A silent collision is a layer or mask bug first | audit flags layer 0 with mask 0; unmatched masks flagged |
| A state asset as source of truth lets you dump and reload the whole game to retest a bug. Dev builds only: never load a player-supplied definition file (stance 4) | dump to a debug folder, reload ignoring cache: values intact |
| A top-level flag, or a plain node between two 2D nodes, cuts transform inheritance | parent moved to x=100: both children stayed at x=10, a normal child went to 110 |
| A list selection emits no selection signal: call the handler. The list requests 0x0: set a minimum size (250 px in the source) | 0 signals, minimum size (0, 0) |
| Craft checks copy the recipe before erasing from it | inventory test |
| A dialog in a captured-mouse 3D game sets the mouse visible and restores the previous mode on close | headless reads mode 0 whatever you set: test windowed or by hand |
| Build a debug god mode early (no gravity, no hurtbox, faster) | concept, not run |
| Version control: ignore the engine's import cache folder, commit id sidecars, LFS patterns in attributes, commit cleanly before an add-on or an engine upgrade | check-attr routes png to LFS |

## Establish first

- 2D or 3D, genre, single or local multiplayer (local multiplayer needs
  one action set per device, not "any device").
- Target platforms (exports are case-sensitive).
- Language and typing discipline.
- Save needs (slots, autosave, versioning, cloud), devices (pads,
  rebinding), and whether a GUI editor has the project open.

Defaults when nobody says otherwise: typed code, the layered layout, a
signals-only event bus, definition assets for data, JSON saves at version
2, input built from the table, and tests.

## Workflow

1. **Project.** Unique user-data folder per project copy, scaffold
   folders, install the core, register the event bus autoload. **GATE:**
   the project file contains the physics engine and stretch lines, with
   at most a handful of autoloads.
2. **Main scene.** Main (always) > Systems; World (pausable) > LevelRoot,
   EntityRoot, EffectRoot; HUD layer 10, PauseLayer 20 (when paused),
   TransitionLayer 30 and DebugLayer 40 (always), with gaps for later
   layers. **GATE:** scene audit has no flags; the pause test shows the
   world still and the transition layer running.
3. **Data.** Write item-definition files (id, max stack, tags, icon,
   world scene). Build the catalog, then validate the definitions.
   **GATE:** 0 problems, unique ids, and the reloaded count equals the
   file count.
4. **Components.** Health (signals, resistances, `died` exactly once),
   hurtbox and hitbox (the hurtbox has an exported health reference and
   a configuration warning), inventory (stacks, leftover, all-or-nothing
   remove), and a thin player script as glue. Keep components dumb.
   **GATE:** the tests, including a real physics overlap that deals 25
   damage.
5. **Save and load.** Add a persist component (save id, properties, the
   target's save-state method) to each saved entity. **GATE:** tests for
   the type round trip, the backup fallback after corruption, the v1 to
   v2 migration (int restored), and the whole game (inventory, health,
   position).
6. **Input.** Edit the input-actions table, run the setup, and use a
   remap UI at runtime. **GATE:** every event on "any device"; tests for
   input parsing, a pad-1 match, conflict moves, and the bindings round
   trip.
7. **Gates.** Typing gate, lint, the bite test (break one guard and watch
   exactly one test fail), and a pack smoke test. **GATE:** all green.

## Numbers

| Value | Measured (original's machine) | Relative to |
| --- | --- | --- |
| Typed vs untyped sort, n=2000 | 82.5 vs 124.1 ms (1.50x; 1.46x to 1.50x over 3 runs) | claimed 116% faster |
| Built-in sort, n=200,000 | 23.5 vs 23.5 ms (1.00) | typing does not help built-ins |
| Test suite | 30 tests, 129 asserts, 0.8 s | bite test: 126 of 129 |
| Exported pack | 1.59 MB, smoke run 0.3 s | no export templates needed |
| Typed clamp vs untyped, 1M calls | 17.1 to 17.9 vs 29.5 to 30.9 ms (1.70x to 1.74x, 4 runs) | typed math helpers |

## Quality gates

- **Measurable:** typing gate returns 0 warnings as errors; lint returns
  no error findings (folder scan, user-storage definition file, unsafe
  deserialization, inner definition asset, constructor without defaults,
  path case); scene audit returns no flags; definition validation returns
  no problems; tests green and the bite test goes red; pack smoke test
  shows the catalog loading inside the pack.
- **Visual:** for any inventory or debug UI, capture windowed, run image
  checks and open the image. Layout and feel belong to the UI and
  gameplay skills.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Plain JSON save | count becomes 3.0, vector becomes a string | native-type-aware encode/decode |
| Reading a node before it is added to the tree | null | set fields in the constructor; read nodes after adding |
| Unsafe method access on a loaded scene | gate failure | type the loaded scene variable, or preload |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_architecture` Python toolkit, GDScript AgentKit
code (`HealthComponent`, `Inventory`, `SaveService`, `InputActions`),
`Resource` / `autoload` / `InputMap` API calls, GUT tests, and headless
`godot` commands. What remains is the part that transfers: the
scene-alone rule, the definition-asset discipline, the JSON-envelope save
model, the input table, and the gates. If you later adopt a specific
engine, re-attach that engine's API to each check — the numbers don't
change.
