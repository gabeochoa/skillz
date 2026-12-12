---
name: 3d-lookdev-loop
description: "Checkpointed visual lookdev loop for real-time 3D games: lock references and a canonical shot list, block scale before materials, capture numbered checkpoints, judge them with a blind fresh reviewer on six axes, roll back to best-so-far on same/worse, and gate perf refactors with 1-1 pixel parity. Use for 3D scene lookdev, visual regressions, shader/art PR review, screenshot comparison, temporal flicker or LOD pop checks, or 'is this better than before' questions in Raylib/Afterhours/glTF games. Not for 2D HUD layout review (layout-qa) or single-asset modeling."
---

# 3D lookdev loop — checkpoints, blind review, rollback

Real-time 3D lookdev fails the same way every time: materials get tuned
before scale is right, a shader change regresses a level nobody re-shot,
and "better" gets decided by the person who built it, from memory. This
loop replaces that with numbered checkpoints, a reviewer who has never
seen the builder's notes, and a standing rule that same-or-worse means
roll back and try a different approach.

## The loop

The phases are **Brief -> Survey -> Block -> Dress -> Look -> Final**.
Keep the run's paper trail in a `work/` folder beside the run directory:
`work/shotlist.json` (shots, references, acceptance criteria) and
`work/reviews.jsonl` (one verdict line per blind review).

### 1. Brief + Survey: lock references and the shot list

- Brief: record target screenshots/references, the shot list (fixed
  canonical camera poses covering all touched levels, times of day, and
  states), and acceptance criteria in `work/shotlist.json`.
- Survey: collect real-world reference photos or target art sheets for
  the scene — never work from vibes alone. If the game is stylized, the
  reference is the style target, not a photograph to copy. Record one
  physical scale anchor (1.8 m human height) and lighting notes (shadow
  direction, shadow length ratio, a lit/shadow surface pair, a
  key-surface anchor) for `realtime-3d-lighting` to calibrate against.
- Name shots after the file they produce (`valley_noon.png`) so
  checkpoints compare like with like.
- Whenever a *shared* shader, material, or lighting rig changes, the shot
  list includes regression shots from every level that uses it, not just
  the level being worked on. Cross-level regressions are the defect this
  step exists to catch.
- Include one shot with a human-scale cue (player, door, 1.8 m figure) in
  any shot where scale could drift. Rocks 10x too big and undersized
  landmarks survive for weeks in shots with nothing familiar to compare
  against.

### 2. Block first: geometry, scale, camera silhouettes

Before materials or lighting detail: masses, proportions, camera
framing, walkable paths and slopes, relative scale. A checkpoint that
only proves "the silhouette and scale read correctly" is a good
checkpoint. Do not let texture work start on geometry whose scale has
not been judged — retinting a wrong-sized rock makes it a
well-textured wrong-sized rock.

### 3. Dress: one topic per checkpoint

Order topics: light -> terrain/architecture -> materials -> flora/props ->
effects/detail. One checkpoint changes one topic. A checkpoint that moves
light *and* materials cannot be judged, because the reviewer cannot say
which change helped, and rollback would throw away both.

Capture with `scripts/look_checkpoint.py`:

```bash
python3 scripts/look_checkpoint.py \
  --run-dir /tmp/lookdev/valley \
  --capture-cmd "./game --screenshots {out}" \
  --mode lookdev
```

It allocates the next checkpoint (`c1`, `c2`, ...), runs the capture
command into it, records per-frame metrics (resolution, mean luma,
5/50/95th percentiles, crushed/blown fractions) plus `git_head` in
`checkpoint.json`, diffs against the baseline, and writes a
side-by-side contact sheet (`compare_cN_vs_base.png`). Archiving an
existing frames directory (`--frames DIR`) works too.

### 4. Blind review: a fresh reviewer who never saw the build

This is the **Look** phase. Send each checkpoint to a fresh reviewer
(subagent or human) who receives **only**:

- the new screenshots (or the contact sheet),
- the best-so-far screenshots (none on round 1),
- the reference images,
- `work/shotlist.json`.

Never the builder's notes, commit message, or intent. A reviewer who
knows what was *supposed* to improve will grade the intention.

The reviewer rates six axes side by side at equal display size —
`camera`, `layout`, `shapes`, `light`, `materials`, `detail` — each
`close` or `off`, then appends one verdict line to
`work/reviews.jsonl`:

```json
{"checkpoint": 3, "against": 2, "verdict": "better|same|worse", "items": {"camera": "close", "layout": "close", "shapes": "off", "light": "off", "materials": "close", "detail": "off"}, "differences": ["biggest diff with exact location", "second diff", "third diff"]}
```

The full rubric (what marks each axis `off`) is in
`references/blind-review-rubric.md`; hand it to the reviewer verbatim.

### 5. Roll back on same or worse

- `better`: promote (`--promote`) and continue from there.
- `same` or `worse`: restore the best checkpoint's state (git
  stash/checkout or the saved config the checkpoint recorded) and try a
  *different* approach to difference #1 rather than tweaking the same
  knob. Do not stack a second tweak on a checkpoint that already failed
  to beat best — that is how scenes drift into local maxima nobody
  chose.

The checkpoint directories are the rollback record: each `cN` is a
complete frame set with `checkpoint.json` (including `git_head`), and
`best.json` names the current best.

### 6. Every flagged defect is a class of problem

When a reviewer flags a defect (a floating prop, a dark level, a popping
impostor), do not fix the instance and close. Ask "where else does this
class occur?", add or run a map-wide audit script that finds every
instance, fix them as a batch, and keep the audit in the game's test set.
One spotted bug is a sample, not a census.

## Perf-parity mode: performance work must not change pixels

A performance refactor has the opposite contract from lookdev: the output
must be *identical*. Gate it mechanically:

```bash
python3 scripts/look_checkpoint.py --frames captures/ \
  --baseline /tmp/lookdev/valley/c3 --no-archive --mode perf-parity
```

It fails when any frame's mean abs RGB diff exceeds
`--max-mean-abs-diff` (default 0.5/255) or its worst pixel exceeds
`--max-px-diff` (default 2.0), and writes a 10x amplified diff heatmap
beside the contact sheet in archive mode. If a perf change legitimately
alters pixels by a hair (a different summation order), say so
explicitly, widen the thresholds by the measured amount, and get that
widening reviewed — never silently re-baseline.

## Temporal checks: stills cannot show flicker

A checkpoint of stills misses shader-grass shimmer, impostor pops, and
post-filter crawl. For any change touching wind, LOD transitions, water,
or post-processing, capture a consecutive frame sequence (24+ frames)
from a locked or slowly drifting camera and run:

```bash
python3 scripts/motion_stability_check.py captures/seq/ "f%04d.png" 0 59 /tmp/motion/
```

The tile analysis (32 px tiles) gates one-frame local/global pops
against their quieter neighbours (smooth multi-frame gusts pass),
stalled/duplicated frames, frozen sequences, seam pops at segment
joins (`--seams`), and drift inside an optional `--static-box`.
`--expect-static` inverts it for sequences that must be perfectly
still. `spacetime.png` stacks scanline strips so shimmer and pops are
visible at a glance.

## Final

Run the cross-level regression shots, `motion_stability_check.py` if
shaders/LODs/impostors/grass/water changed, the class-of-problem repo
audits, and attach before/after comparison sheets to the PR.

## Game adapters

Capture commands differ per game; the loop does not.
`references/game-adapters.md` gives the concrete capture/audit commands
for Cartographer, PharmaSea, and Mailboy, and the pattern for adding a
new game: a deterministic capture command, named shots, and an audit
entry point.

## Output when invoked on a scene

Deliver, in order:

1. **Shot list** — named cameras, including cross-level regression shots
   for any shared shader/material touched.
2. **Checkpoint table** — `cNN`, topic changed, blind verdict, top-3
   differences, promote/rollback decision.
3. **Class-of-problem audits** — for each flagged defect, the map-wide
   check that now covers the class.
4. **Gate evidence** — `look_checkpoint.py` metrics, perf-parity result
   if the change claims to be pixel-neutral, `motion_stability_check.py`
   result if the change touches motion/LOD/post.

## Anti-patterns

- Grading your own checkpoint from memory of what you intended.
- Two topics in one checkpoint, then arguing about which one worked.
- "Same" verdicts accepted and built on instead of rolled back.
- Fixing the one floating rock the reviewer saw; not auditing the map.
- Re-shooting only the edited level after a shared shader change.
- Re-baselining a perf-parity failure instead of explaining the pixels.
- Judging scale in shots with no human-sized reference.
