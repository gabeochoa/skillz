---
name: game-feel-2d
description: Use when building or tuning a 2D game in any engine (not Godot-specific): make a platformer or top-down controller that feels right (coyote time, jump buffer, jump height, corner correction), design a camera that doesn't jitter or stutter, get pixel art crisp with integer scaling, lay out tiles/terrains that pick the right tiles, or set up collision layers cleanly. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# 2D Game Feel (engine-agnostic)

Adapted from `scenario-godot-2d` (Scenario Labs, MIT) — the expert knowledge
distilled out of its Godot-specific implementation. The Godot original proves
each claim live in Godot 4.7.2 with measured numbers; this version keeps the
numbers and the checks, and leaves the API calls to your engine.

Expert level in 2D means feel and pixels are measured, not eyeballed: a jump
has a height in tiles and a coyote window in frames, a camera has a lag in
pixels, a pixel-art screen has an integer factor and a fringe count. Build
controllers and cameras in code, prove them with deterministic runs and frame
read-backs, and only then call them done.

## Stance (the expert delta)

1. **Feel is numbers you can test.** Solve gravity and take-off speed from
   jump height and time to apex, and make the height a multiple of the tile
   size. A discrete physics step loses about v·dt/2 of the height (measured:
   53.5 px for a 56 px design at 60 ticks) — add g·dt/2 back to land on the
   design height.
2. **Forgive in time and space.** Coyote time, jump buffer, corner correction,
   and a jump cut are each a few lines. Count windows in whole physics ticks,
   not float timers: a float timer gave 5 coyote moves for 0.1 s instead of 6.
   Standard starting values: coyote ~0.1 s, jump buffer ~0.1 s.
3. **Top-down: approach, don't do length arithmetic.** Accelerate with an
   approach/move-toward function and clamp the resulting speed; subtracting
   decel from the speed's length goes negative and vibrates (measured: 55
   sign flips in 60 ticks). Steering never arrives without a minimum step.
4. **A camera is designed, not parented.** Lookahead, ignore jumps and
   re-baseline on landing, damping, shake with an off switch. Damping lags by
   speed/damping and eats lookahead: 32 px of lookahead gave a 16 px lead at
   120 px/s, so state both numbers. Zoom with the camera's zoom, never by
   resizing the viewport.
5. **Jitter is a tick-rate problem.** When the display refresh (e.g. 144 Hz)
   doesn't match the physics tick rate (e.g. 60 Hz), the camera/player will
   step unevenly unless the engine interpolates physics between ticks.
   Measured: with interpolation on, 0.289 px RMS error for every camera setup;
   without it, the background stepped 0, 1, 2 px and smoothing made the player
   wobble 3 px. Run the camera update on the physics tick when interpolation
   is off; let the engine force it when interpolation is on.
6. **Pixel-perfect is a stretch decision.** Integer scaling locks everything
   to art pixels, lights included. 640x360 and 320x180 both integer-scale to
   720p, 1080p, 1440p and 4K with no bars — pick by native art size. Ship
   exclusive fullscreen: a 1 px strip drops 640x360 on 4K from 6x to 5x
   (measured). For locked art with a gliding camera, render at base + 2 px
   and shift the upscaled image by the remainder.
7. **Tiles are data you can audit.** One layer per layer, an external tileset,
   terrain mode matched to the tile count, and adjacency/peering bits checked
   cell by cell. Paint the land, never the water side; in an editor, paint
   bits outer ring first, then the center cross. Pick a dual grid (16 tiles,
   display layer offset half a tile) when every corner must round the same.
   Then look at a captured frame, because index checks pass on wrong art.
8. **Generated art is checked before import.** Find the pixel scale and grid
   phase, snap if off-grid, register every clip on its feet line, and check
   the key-color fringe under linear filtering.
9. **Physics layers are named and single.** One collision layer per object,
   many masks; name layers by what the checker needs ("bombable"). A new body
   starts on layer 1 and mask 1: adding a layer without clearing layer 1
   gives 2 bits (measured).

## Establish first

| Question | Why it changes the plan | Default |
| --- | --- | --- |
| Pixel art or smooth 2D? | stretch mode, filter, light resolution, camera method | pixel art: base 640x360 (320x180 for very small art), integer scaling, nearest-neighbor filter, exclusive fullscreen |
| Locked grid or smooth camera over pixels? | integer lock alone, or render at base + 2 px and shift | smooth camera via base + 2 px render when the camera moves slowly |
| Platformer or top-down? | grounded vs floating controller, which movement model | from the brief |
| Tile size and terrain style | 47-blob, 16-tile sides, or dual grid | 16 px, 47-blob terrain |
| Target displays | integer factors and bars | 1280x720, 1366x768, 1920x1080, 2560x1440, 3840x2160 |
| Refresh and networking | physics interpolation on or off | on (off for networked games with their own smoothing) |
| Art source | hand-made, generated, placeholder | placeholders until art lands |

## Checks (prove it, don't eyeball it)

- **Jump height:** measure the apex in pixels/tiles against the design
  height; account for the v·dt/2 discrete-step loss.
- **Coyote/buffer windows:** count the forgiving moves in whole ticks for a
  0.1 s window; expect 6 ticks at 60 Hz, not 5.
- **Camera lead:** state lookahead and measured lead separately (e.g. 32 px
  lookahead, 16 px lead at 120 px/s).
- **Jitter:** capture frames at the target refresh; background steps should
  be uniform and the player should not wobble.
- **Pixel scale:** verify integer factors on every target display; check for
  a 1 px strip dropping the scale.
- **Tiles:** audit adjacency bits cell by cell, then look at a captured frame.
- **Layers:** verify each body sits on exactly one layer and the masks match
  the design.

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally left
out here: the `gd_2d` Python toolkit, GDScript AgentKit code, `Camera2D`
/ `TileMapLayer` / `TileSet` API calls, and the headless `godot --headless`
test runs. What remains is the part that transfers: the principles, the
measured numbers, and the checks. If you later adopt a specific engine,
re-attach that engine's API to each check — the numbers don't change.
