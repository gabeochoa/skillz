---
name: game-dev-workflow
description: Use when driving any game engine or build without a mouse, or when setting up the working loop for a game task: run work headless and verify it with numbers, pick the right execution channel, keep one writer per project, measure on the real target, look at frames and check them by machine, test with contracts that have been seen failing, and hand work between specialists with evidence. Engine-agnostic: the protocol and the checks transfer; adapt the commands to your engine.
license: MIT
---

# Game Dev Workflow (engine-agnostic)

Adapted from `scenario-godot-expert` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2; this version keeps the
protocol and the checks, and leaves the engine commands to your tools.

Expert game work is a loop run against evidence: set the budget, build one
stage, measure it, look at it, fix it, advance. An agent without a mouse gets
there by picking the right channel, passing only on a machine-readable
result, and never trusting one signal alone.

## Stance (the expert delta)

1. **Headless output is the truth; the editor's output panel is not.** Output
   panels scrape stale lines and do not list every project error. Run the
   engine binary itself and read its console. Pass on a structured result
   envelope plus a log scan, never on "it exited": a script with a parse
   error can exit 0, and so can a script path the engine cannot find.
2. **One writer per project.** A GUI editor holding a project keeps its own
   copy of the open scenes, so its next save can overwrite a headless edit;
   merged scene files can fail to parse. Refuse a project a GUI editor has
   open; work through that editor or ask the user to close it. Never close
   an editor or engine process you did not start.
3. **Milliseconds against a budget, on the target.** Measure before
   optimizing; profile on the real device class, thermals included. Headless
   frame time is loop time, not game cost; windowed frame time on a display
   is pinned to the refresh. Judge GPU ms and CPU ms separately.
4. **Look AND check.** Every frame goes through machine image checks and a
   contact sheet you open. Headless draws nothing, so captures need a
   windowed run. After AI asset import, check facing, animation direction,
   tile seams and camera jitter by eye.
5. **Tests are the contract.** Assert on signals and public results, not
   internals; bound every wait (2–5 s); prove the test bites by emptying
   the function and watching it go red.
6. **Design for a mouseless driver.** Split body and brain so a test brain
   can steer a character. Headless has no mouse device, yet GUI input still
   tests headless if the input is injected at the viewport with logical
   (not window-pixel) coordinates. Levels hold a spawn point, not the
   player.
7. **Edits persist only with ownership and a save.** Adding a child alone is
   invisible in the scene dock and lost on save; script edits bypass undo
   unless routed through the editor's undo manager.
8. **Be honest about visual editors.** Visual shader graphs, animation
   trees, tileset and theme editors, and particle inspectors are visual;
   the agent writes the text form or builds the resource in code, and names
   the GUI path for a human. Pick a live-editing bridge by feedback
   fidelity, not tool count.

## Execution channels

| Channel | Use for | Rules |
| --- | --- | --- |
| **Headless job** | logic, data, audits, scene building, imports, tests, exports | default channel; a watchdog ends a hung job |
| **Windowed job** | anything that must render: screenshots, sequences, GPU time | small window, focus handed back; cap concurrent windowed runs |
| **Headless editor** | editor-interface work: open, edit and save scenes | wait frames before editor calls; without editor mode those calls fail |
| **GUI editor + bridge** | the user's open editor: live tree, selection, undoable edits | only when the user has the editor open; project-local config only |
| **Running game + bridge** | drive a running game (input, eval) | needs a game-side hook on a port |

Prefer the headless channels; add a bridge for live scene inspection.

## Establish first

Ask once, then run: target platforms and lowest device; frame budget
(default 60 fps desktop, 30 fps mobile); 2D or 3D; renderer per platform;
art style and pixel art or not; whether the user's editor has the project
open; the deliverable. Then audit the project and write the renderer,
physics engine, stretch mode, main scene and autoloads into the plan.

## Workflow (the expert loop)

1. **Brief in numbers.** Budgets per platform, resolution, scale, style.
   GATE: every later check has a number to compare with.
2. **Project.** Create from the engine's own project template, never a
   hand-written project file (hand-written files miss defaults). GATE: the
   project audit has no flags.
3. **Baseline.** Check all scripts, audit the scene, captures from fixed
   views, a profile if performance matters. GATE: zero parse and script
   errors; flags fixed or listed; sheet opened.
4. **Build one stage** with small idempotent jobs (get-or-create, ownership
   set, explicit save). Route domain work to its owner skill.
5. **Measure.** Audit, tests, profile, or the export result. GATE: numbers
   against the brief.
6. **Look AND check.** Same views, machine image checks, contact sheet
   opened, judged with the domain skill's critique. GATE: no flag that
   fails the check, the change visible (changed fraction above 0).
7. **Fix before advancing**, one change at a time; a before/after
   comparison proves parity or gain.
8. **Deliver with evidence.** Each step with its command, then **Verified**
   (what ran, result file, number or frame) and **Assumed** (not run,
   defaults). Never call a scene, shader, level or build done without
   numbers and a frame you looked at.

## Numbers

| Value | Relative to |
| --- | --- |
| 16.67 / 33.33 ms | frame budget at 60 / 30 fps |
| 6.9 ms | headless frame pacing floor from the low-processor sleep; benchmark with a fixed fps and time the work |
| 0.2 s / ~10 s | a small headless job; a hung job stopped by the watchdog (20 s timeout) |
| 60.8 / 75.0 / 41.4 MB | macOS universal / Linux x86_64 / web export of a base 3D project (measured on the original's machine) |

## Quality gates

- **Measurable:** result ok with zero parse, script and shader errors;
  all checks pass; tests green with tests > 0; audit flags fixed or
  justified; budget check ok (p95 under target, hitch ratio at most 1%);
  export exit 0, artifact size recorded, pack listing shows the expected
  files.
- **Visual:** every capture passes machine image checks (fails on
  all-black, all-white, uniform, transparent) and was opened in a contact
  sheet; before and after from the same views.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Trusting exit codes | parse error, exit 0 | read the log |
| Hand-written project file | wrong physics engine, stretch disabled, UI does not scale | create from the engine template, or set the keys |
| Capture headless | 0 frames drawn | windowed capture |
| GPU timing on an API that reports 0 | gpu_ms 0 | profile on the driver that reports it |
| Export output inside the project | build imported and packed next time | outside the project, or ignored |
| Clones sharing a user data folder | saves and caches of other clones show up | isolate the user dir per clone |
| Per-frame timing monitor | the same value on every row (monitors refresh ~once per second) | wall-clock timing or sentinel nodes |

## Team routing

Route a brief to its owner skill: architecture (structure, signals, data,
save), 2D (sprites, tiles, feel, camera, pixel-perfect), 3D world
(controllers, blockout, terrain, import), rendering/lighting (renderer,
GI, fog, shadows, post), shaders, VFX, animation, UI, gameplay (state
machines, AI, navigation, combat), audio, multiplayer, pipeline automation
(CI, tests, imports), performance/export. A cross-cutting item has one
owner; name the second skill in the brief. Every handoff packet carries:
project path and channel, the brief in numbers, what was done with its
commands, evidence (result JSON, contact sheet and flags, budget CSV,
test totals, export sizes), Verified, Assumed, open issues, and a fence
(what the receiver may touch). The receiver reproduces one piece of
evidence before building on it.

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_*` Python toolkit, GDScript AgentKit jobs, the
`--headless` / `--import` / `--check-only` CLI flags, `AGENT_RESULT`
envelopes, and the Godot 4.7 trap list. What remains is the part that
transfers: the loop, the channel discipline, the gates, and the handoff
contract. If you later adopt a specific engine, re-attach that engine's
commands to each step — the protocol doesn't change.
