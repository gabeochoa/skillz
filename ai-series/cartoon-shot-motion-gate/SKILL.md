---
name: cartoon-shot-motion-gate
description: >-
  Per-shot motion gate for the Lady & Friends cartoon pipeline: does the
  character actually move when the story says they move? Runs on a single
  animated shot BEFORE it is spliced into the episode. Use when a shot has
  been animated (warp, clip, or re-render) and needs a MOVING/FROZEN verdict
  before assembly; when a numeric motion gate passes suspiciously often; and
  when a shot is a push-in/zoom where frame change is not character motion.
  Triggers on "is this shot moving", "frozen shot", "slideshow", "warp
  verification", "character motion vs camera motion".
metadata:
  version: 1.0.0
---

# cartoon-shot-motion-gate

The cartoon's version of "the people on screen aren't actually talking."
Gabe caught it on Cold Transmission S1E1 v2 after a full build was assembled:
voices playing over still mouths, a speaker/mouth mismatch, scenes that move
too slowly. In the cartoon the same failure is a character frozen while the
story beat happens — the slideshow problem. The v14 review found 22 s frozen
(31% of the episode) and the v19 review found ~20 s frozen, both AFTER the
full episode was built and reviewed. This gate runs on a single shot BEFORE
assembly, so a frozen shot never reaches the splice.

## The lesson that built this gate

The ≥3 MAD freeze-gate threshold does **not** reject the known-bad v14 S13.
It reads 13.42 / 7.04 / 4.58 there — the dissipating flour puff carries the
subject box over threshold even though Pickles himself is pixel-identical
for 3 s. The v15 reviewer proved this first-hand, demoted the threshold to a
supporting check, and judged motion from the cross-version diff + viewing
instead. The builder's freeze gate has the same flaw. **A numeric threshold
that passes the known-bad is not a gate; it is a report that says PASS.**

## When NOT to use this skill

| Situation | Use |
|---|---|
| A full assembled episode needs a verdict | The episode review (fresh independent review), not this gate |
| A shot has no prior version to compare against | The viewing check below (start-vs-end frames) — there is no cross-version diff without a prior version |
| Judging whether the motion is *good* (a wave vs a drift) | Viewing + the reviewer's judgment — this gate proves motion is present, not that it reads as a gesture |

## The decisive instrument

**Same-second cross-version diff-maps + tight-box phase correlation.**
The reworked shot is a warp (or re-render) of a prior version's frames, so
comparing v_new(t) vs v_old(t) **at the same second** cancels zoom + line
boil entirely — any difference IS the warp. This is the v15 review's
instrument, validated by its own controls before it is trusted on the warps.

### Steps

1. **Decode both versions fully, sequentially, no seeking.** One ffmpeg
   decode to raw RGB per version, analysed in decode order. No fps filter,
   no `-ss` seeking, no frame-number access. (The fps filter drifts on
   concat files — the v14 reviewer's fps=1 extraction failed anchor checks
   at 16.51 dB and was discarded.)
2. **Build the diff-map** for each second: `|v_new(t) - v_old(t)|` per pixel.
   The warp region is the bounding box of non-zero diff. Everything outside
   it must read exactly 0.
3. **Tight-box phase correlation** on a box fully inside the diff-map bbox,
   around the subject (paw, head, body — not the background). Report the
   measured displacement (dx, dy) and the correlation peak.
4. **Validate the instrument with controls first:**
   - Untouched shots read exactly 0.0 shift, peak 1.00 (pixel-identical).
   - Unwarped regions inside reworked shots read exactly 0.0.
   - The guarded statue / unwarped background reads 0.0.
   If a control does not read 0.0, the instrument is broken — fix it before
   trusting any warp measurement. (Two early wide-box zeros in the v15
   review were box-contamination artifacts — the boxes contained mostly
   static background — and were corrected with diff-map-guided tight boxes,
   which then read exactly the claimed displacements. The wrong boxes are
   documented, not hidden.)
5. **Viewing.** View the shot's start-vs-end frames side by side at full
   resolution, plus 2× crops of the warped subject. The test is the task's
   bar: does the shot's subject change pose or position relative to the
   scene — not does the frame change. A push-in/zoom moves every pixel and
   passes any numeric gate while the characters sit frozen. If the
   characters are in identical poses at start and end, it is a zoom, not
   motion, and the shot reads as a slideshow.

### Verdict

- **MOVING** — the subject translates ≥ ~10 px relative to the scene
  (measured by the tight-box correlation), the diff is confined to the
  claimed warp region, controls read 0.0, and viewing confirms a pose or
  position change. (v15's warps measured 14–21 px — thin but real.)
- **FROZEN** — the subject translates ~0 px relative to the scene, or the
  only change is zoom/boil. The shot does not go into the assembly.
- **THIN** — the motion is real but small (14–21 px, subtle even at 2×).
  Passes the gate, but recorded: if the shot is reworked for any reason, a
  bigger excursion strengthens it. (v15: S01 hook is a 16 px drift, not a
  wave; S03 lean, S10 bow, S13 dip are subtle even at 2×; S07b passes on
  Niblet's lean alone with Lady fully frozen.)

## The supporting check (never the judgment)

The 1 s-pair subject-box MAD (threshold ≥3) is a supporting check only.
It is recorded alongside the verdict, never the verdict itself — it failed
its known-bad test on v14 S13 (13.42/7.04/4.58 on a frozen shot). The same
applies to any whole-frame motion gate: it measures FRAME CHANGE, not
character motion, and a push-in scores huge while the characters sit in
identical poses.

## The three obligations (per `gating`)

**1. Anchor outside the pipeline.** The prior version's frame at the same
second — the warp's own source. Any difference IS the warp. Plus the
untouched-shot controls (0.0, peak 1.00), which the producer did not choose.

**2. Known-bad it demonstrably rejects.**
- v14 S13 (Pickles pixel-identical for 3 s): the ≥3 MAD threshold reads
  13.42/7.04/4.58 and PASSES it — this is the known-bad that demoted the
  threshold. The cross-version diff reads 0.0 on Pickles and REJECTS it.
- v14's frozen push-ins (S01/S03/S04/S07b/S08/S10): subject translates 0 px
  relative to the scene; v15's read 14–21 px. The method returns exactly
  0.0 where nothing changed and the claimed displacement where it did.

**3. What it cannot catch.** The measurement proves the warp is present at
the claimed displacement, not that a viewer perceives it as a gesture — the
amplitude judgment (14–21 px = small but real) rests on viewing. It cannot
distinguish a warp defect from a deliberate warp effect — the intent is read
from the build note (e.g. the S08 counter sag: the plate "stays on the
counter", the counter never meant to move — the sag contradicts it, so it
is a defect). It cannot catch motion below ~1 grey level, or a warp that
moves the subject while deforming it (the S04 stretch reads as a reaching
climb only because viewing says so).

## Where it slots into the pipeline

**Per-shot stage, before assembly.** After a shot is animated (warp, clip,
or re-render) and before it is spliced into the episode. The shot's
builder runs the gate on their own shot; the episode reviewer re-runs it
on the assembled file as a cross-check (the v15 review did exactly this).
A shot that reads FROZEN never reaches the splice — the v14/v19 cost (a
full build + a full review to learn 22 s / ~20 s were frozen) is paid once,
at the shot, not at the episode.

## Anti-patterns

| Anti-pattern | Why it survives review |
|---|---|
| **A whole-frame MAD threshold as the judgment** | A push-in moves every pixel each frame (per-frame medians 2.59–7.92 in the push-ins) and passes while the characters sit frozen. The threshold measures frame change, not character motion. |
| **Start-vs-end phase correlation within one version** | Unreliable on this morphing source (peaks 0.03–0.13, garbage shifts of +111.9 / −198.9 px in S07b and the wall control, first-hand in the v15 review). Discard it; only same-second cross-version correlation is used. |
| **A wide correlation box** | A box containing mostly static background reads 0.0 even when the subject moves — a false FROZEN. Use diff-map-guided tight boxes, fully inside the diff bbox. |
| **A freeze gate validated only on moving shots** | The gate must be run against the known-bad frozen shot (v14 S13) and go red. A gate that has never seen a frozen shot has never been tested. |
| **Trusting the builder's freeze gate** | The builder's gate shares the builder's threshold and the builder's box class — the same flaw, the same blind spot. The reviewer's instrument is independent of the builder's. |

## References

- `gating` — every gate owes an anchor, a known-bad, and a can't-catch.
- `parsing-video` — contact sheets + seams for the cross-cut view (do NOT
  run its scripts as-is on concat files: `-ss` before `-i` is unreliable
  there; use output seeking / full decode).
- REVIEW-v14.md, REVIEW-v15.md — the v14 frozen-shot finding and the v15
  review's method section (§0, §5), including the known-bad test that
  demoted the MAD threshold.
