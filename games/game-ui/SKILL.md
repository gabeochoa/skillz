---
name: game-ui
description: Use when building game UI in any engine: menus, HUD, responsive layouts across phone, tablet and desktop, touch targets, safe areas, text scaling and localization, damage numbers, health bars, inventory grids, or UI that looks right in the editor but breaks on a real device. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game UI (engine-agnostic)

Adapted from `scenario-godot-ui` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2 with measured numbers; this
version keeps the numbers and the checks, and leaves the API calls to your
engine.

Expert level here means the layout is proven on real aspect ratios, not
in the editor: a square base resolution with stretch and expand, touch
targets measured in physical pixels, text contrast checked against WCAG,
and every dynamic label measured for its per-frame cost.

## Stance (the expert delta)

1. **Square base, stretch and expand.** A square base (720x720 in the
   original) with canvas-items stretch and expand mode adapts to any
   orientation without a separate layout. An orientation sensor switches
   the layout; the base stays square.
2. **Touch targets are physical pixels.** 126 px on a phone, 96 px on a
   tablet (48 dp). A button 88 logical pixels at a 720 base becomes 132
   px on a phone — big enough. Measure the rendered size, not the
   logical size.
3. **Scale is a multiplier on the base, not on the screen.** UI scale
   1.5 on a 1080x2400 screen in both orientations; 3.0 on 4K; 1.0672 on
   1366x768. A 1152x648 base gives 0.9375x canvas on a phone and three
   undersized buttons — the square base avoids this.
4. **Contrast is WCAG, not taste.** 4.5:1 for body text, 3:1 for large
   text. Check the actual rendered colors, not the palette swatch.
5. **Damage numbers are cheap if the text is shared.** 200 labels cost
   1.1 to 1.5 ms when the text is new every frame, 0.17 to 0.23 ms for
   10 per frame, under 0.1 ms for the same text. A shared text mesh
   renders 400 labels in 1 draw; separate labels cost 800.
6. **Safe area is a margin, not a guess.** Top margin 104 px at 1.5x
   scale, 82 px at 2x. Measure the device's safe area and apply it as a
   margin; do not hard-code a notch offset.
7. **A list selection emits no signal.** Call the handler directly when
   the selection changes programmatically. A list requests 0x0 size:
   set a minimum size (250 px in the original).
8. **Text server data is about 4 MB.** Budget it; do not load every
   font for every language. Load the fonts the game needs.

## Establish first

- Target devices (phone, tablet, desktop, TV) and their resolutions.
- Orientations (portrait, landscape, both).
- Languages and fonts (localization changes text length and font data).
- Input (touch, mouse, gamepad, keyboard).
- Whether the UI is in-engine or a web view.

## Workflow

1. **Base layout.** Square base, stretch and expand, orientation sensor.
   GATE: layout correct at 720x720, 1080x2400 portrait and landscape,
   1366x768, 4K.
2. **Touch targets.** Every interactive element measured in physical
   pixels on each target device. GATE: phone targets at or above 126 px,
   tablet at or above 96 px.
3. **Text.** Contrast checked, fonts loaded, dynamic labels measured.
   GATE: WCAG 4.5:1 body, 3:1 large; label cost within budget.
4. **Safe area.** Device safe area applied as margins. GATE: no UI
   under a notch or home indicator on any target device.
5. **Lists and selection.** Selection handler called on programmatic
   change; minimum sizes set. GATE: handler fires; list visible.
6. **Look.** Windowed captures on each aspect ratio, contact sheet,
   open it. GATE: nothing clipped, nothing undersized, nothing under
   the safe area.

## Numbers

| Value | Measured (original's machine) | Relative to |
| --- | --- | --- |
| Square base | 720x720, canvas-items stretch + expand | — |
| UI scale | 1.5 on 1080x2400 both orientations; 3.0 on 4K; 1.0672 on 1366x768 | — |
| 1152x648 base on a phone | 0.9375x canvas, three undersized buttons | square base avoids this |
| HBox ratios 1:3 in 400 px | 96 and 290 of 386 px | — |
| Touch target | 126 px phone, 96 px tablet (48 dp) | — |
| Button 88 logical at base 720 | 132 px on phone | — |
| WCAG contrast | 4.5:1 body, 3:1 large text | — |
| Damage trail timer | 0.4 s | — |
| Text server data | about 4 MB | — |
| 200 labels, new text per frame | 1.1 to 1.5 ms | — |
| 200 labels, 10 new per frame | 0.17 to 0.23 ms | — |
| 200 labels, same text | under 0.1 ms | — |
| UI scale 1.5 on 1280x720 canvas | becomes 853x480 | — |
| Safe-area top margin | 104 px at 1.5x, 82 px at 2x | — |

## Quality gates

- **Measurable:** layout correct on every target aspect ratio; touch
  targets at or above the physical minimum; contrast at or above WCAG;
  label cost within budget.
- **Visual:** captures on each aspect ratio opened. Look for clipped
  text, undersized buttons, UI under a notch, and a list that renders
  at 0x0.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Wide base on a phone | 0.9375x canvas, undersized buttons | square base |
| Logical-size touch targets | 88 logical is fine in the editor, too small on a phone | measure physical pixels |
| Contrast by eye | fails WCAG on a real device | measure the rendered colors |
| Separate label per damage number | 800 draws for 400 labels | shared text mesh |
| Programmatic selection | handler never fires | call it directly |
| Hard-coded notch offset | wrong on the next device | device safe area as a margin |
| Every font loaded | 4 MB plus per font | load only the fonts needed |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_ui` Python toolkit, GDScript AgentKit code,
`Control` / `CanvasLayer` / `TextServer` API calls, and headless `godot`
test runs. What remains is the part that transfers: the square-base
rule, the physical touch-target numbers, the WCAG gates, and the label
costs. If you later adopt a specific engine, re-attach that engine's API
to each check — the numbers don't change.
