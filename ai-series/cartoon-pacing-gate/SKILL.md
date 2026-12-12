---
name: cartoon-pacing-gate
description: >-
  Shot-length pacing gate for the Lady & Friends cartoon pipeline: are the
  shots fitted to their beats, or do long takes stall the episode? Runs on
  the assembly spec BEFORE the episode is built. Use when an assembly spec
  is written or revised; when a review flags pacing or frozen holds; and
  when an editorial re-cut is planned. Triggers on "pacing", "shot length",
  "too long", "frozen hold", "trim", "re-cut".
metadata:
  version: 1.0.0
---

# cartoon-pacing-gate

The cartoon's version of "some scenes move too slowly and some shots run
too long." Gabe caught it on Cold Transmission S1E1 v2 after a full build
was assembled. In the cartoon the same failure is long takes with dead air
inside them: the v19 review found pacing FAIL (mean shot length 6.9 s,
median 8 s, 10 of 14 shots over 6 s) and ~20 s of literally still frames
across five shots — all AFTER the full episode was built and reviewed. The
v20 re-cut fixed it editorially (mean 5.0 s, median 5 s, 0 frozen), but the
trim list was derived from the review, not from the spec. This gate runs on
the assembly spec BEFORE the build, so a stalled episode is never built.

## The bar

**~3 s per cut.** Mean shot length ~3 s, median ~3 s, no shot over 6 s
without a reason. This is the bar the v19 review applied and the v20
review carried: v20 cleared with pacing "improved, not at bar" (mean 5.0 s,
median 5 s) because the v19 review's own clearance terms made pacing a
stretch goal, not a blocker — "the episode can clear on (a) no frozen 1 s
pairs, (b) hook moves past second 2, (c) end card exists, with pacing noted
improved-but-not-at-bar." A cut that clears on (a)–(c) with pacing at 5 s
is shippable; a cut at 6.9 s / 8 s with frozen holds inside it is not.

## When NOT to use this skill

| Situation | Use |
|---|---|
| A single shot's internal pacing (a hold inside a moving shot) | `cartoon-shot-motion-gate` (the burst-and-hold cadence) + viewing — a shot-length gate cannot see inside a shot |
| A full assembled episode needs a verdict | The episode review — this gate runs on the spec, before the build |
| Deciding whether the story is *good* | `cartoon-exposition-gate` — pacing is about length, not legibility |

## Method

### 1. Build the shot-duration table from the spec

From `episodes/EP<N>-shots.json` + the assembly spec's per-shot durations
(or the per-shot clip lengths, for a re-cut). Columns: shot, start, end,
duration, beat (what happens in the shot). No build, no decode — this is a
table check on the spec.

### 2. Measure

- **Mean shot length** (content only, excluding the end card).
- **Median shot length.**
- **Shots over 6 s** (count + list).
- **Longest shot.**
- **Frozen-hold candidates:** any shot whose beat is a single held pose
  (a gaze, a landing hold, a tail) lasting > 2 s — flag for the motion gate
  (`cartoon-shot-motion-gate`) to verify, because a long take with a held
  pose is where the frozen holds hide. (v19: S02 frozen t2–6, S01 t8–13,
  S05 t30–34, S10 landing hold t69–74, S12 tail t89–91 — all inside shots
  whose durations looked unremarkable on the table.)

### 3. Verdict

- **PASS** — mean ≤ ~5 s, median ≤ ~5 s, no shot over 6 s without a named
  reason (a fall, a travel, a payoff beat that needs the time). The spec
  goes to build.
- **TRIM** — mean > 5 s or median > 5 s or ≥ 3 shots over 6 s. The spec
  is returned with a trim list BEFORE the build: cut the frozen holds
  (the v20 trim list is the template — S02 end on the gleam pulse ~2.5 s,
  cut S01 t8–13, cut S05 t30–34, trim S10's landing hold to ~2 s, trim
  S12's tail), and re-cut long takes into more beats where the story
  allows. The v20 build measured its trims (73.5 s vs the review's ~76 s
  estimate) because the S04-tail still and the S05 freeze extension to
  t35.5 were measured, not assumed — the gate's trim list is a target, the
  builder's boundary probe is the measurement.
- **FAIL** — mean > 6.5 s or median > 7 s or frozen holds inside the takes
  (the v19 numbers: mean 6.9 s, median 8 s). The spec does not go to build
  until the trims are applied. This is the v19 state, caught at spec time
  instead of after a full build + review.

## The three obligations (per `gating`)

**1. Anchor outside the pipeline.** The v19 review's clearance terms
((a) no frozen 1 s pairs, (b) hook moves past second 2, (c) end card
exists) plus the v20 review's pacing table (mean 5.0 s, median 5 s —
improved, not at bar). The ~3 s bar is the bible's pacing rule, not the
builder's estimate.

**2. Known-bad it demonstrably rejects.**
- v19 (mean 6.9 s, median 8 s, 10 of 14 shots over 6 s, ~20 s frozen):
  the gate reads TRIM/FAIL on the spec table alone, before any frame is
  decoded.
- v20 (mean 5.0 s, median 5 s, 5 of 14 over 6 s, 0 frozen): the gate reads
  PASS-with-stretch-goal — the same table, the same thresholds, a
  different verdict. The gate distinguishes them.

**3. What it cannot catch.** Shot lengths, not motion inside a shot. The
v20 review's cadence note is the hole: sub-second holds of 0.5–1.5 s
inside otherwise-moving shots (burst-and-hold cadence, inherent to the
source clips) are invisible to a shot-length gate — every 1 s pair reads
moving, but the episode still feels measured rather than snappy in
places. The gate also cannot catch a shot that is the right length but
holds a single frozen pose for its whole duration — that is the motion
gate's job (`cartoon-shot-motion-gate`), and the two gates are run
together: pacing on the spec, motion on the shot.

## Where it slots into the pipeline

**Assembly-spec stage, before the build.** When the assembly spec is
written (or when a re-cut is planned), the gate runs on the shot-duration
table. A spec that reads TRIM or FAIL gets its trim list before the build
starts — the v19→v20 editorial trim is the example, but done at spec time
instead of after a full review. The episode reviewer re-checks pacing on
the assembled file (the v20 review did: mean 5.0 s, median 5 s), but the
gate's job is to prevent a stalled episode from being built in the first
place.

## Anti-patterns

| Anti-pattern | Why it survives review |
|---|---|
| **Judging pacing from the episode's total runtime** | A 73.5 s episode can be well-paced or stalled; the mean/median and the over-6 s list are the signal, not the total. v19 (97 s) and v20 (73.5 s) differ by 23.5 s, but the gate reads the shot table, not the clock. |
| **Trimming by the review's shorthand alone** | The review's "~76 s" estimate was 2.5 s off — the builder's boundary probe found the S04-tail still and the S05 freeze extension to t35.5. The gate's trim list is a target; the cut points are measured on the file, not taken from the review. |
| **Treating the ~3 s bar as a hard fail** | The v19 review's own terms made pacing a stretch goal, not a blocker — v20 cleared at 5.0 s. A gate that fails v20 would block a shippable episode. The bar is ~3 s; the fail line is ~6.5 s / 7 s with frozen holds. |
| **A pacing gate with no frozen-hold flag** | Long takes are where the frozen holds hide. A shot-duration table without a held-pose flag passes v19's S01 (9 s, frozen t8–13) on length alone. Flag every held-pose beat over 2 s for the motion gate. |

## References

- `gating` — every gate owes an anchor, a known-bad, and a can't-catch.
- `cartoon-shot-motion-gate` — the per-shot motion gate; run together with
  this one (pacing on the spec, motion on the shot).
- REVIEW-v19.md (§2, §12), REVIEW-v20.md (§2, §3) — the v19 pacing FAIL
  and the v20 pacing table, including the clearance terms that made pacing
  a stretch goal and the cadence note the shot-length gate cannot catch.
