---
name: catching-dialogue-video-defects-early
description: "Catches speaker-mouth, pacing, and plot-clarity defects in dialogue video before the full build is assembled. Use when building or reviewing an episode with spoken dialogue, animated or live-action, before animating every shot or cutting the final assembly, when a voice plays over a face on screen, or when a fresh viewer cannot follow the plot."
metadata:
  version: 1.0.0
---

# Catching Dialogue-Video Defects Early

Four defects survive every post-assembly review because they are only caught
after the whole episode is built: voices over still mouths, voices belonging
to the wrong person on screen, shots that run too long with no beat, and a
plot a fresh viewer cannot follow. This skill moves all four checks to
**before the full build is assembled** — shot-list lock, first-clip test, and
rough-cut gate — so a defect costs one clip, not eighteen.

## The three checks

### 1. Speaker / mouth attribution — the talking-face check

For every dialogue line, the person on screen must be the person talking,
and their mouth must move while their voice plays.

- **At shot-list lock (on paper):** every dialogue line names its on-screen
  speaker. The keyframe for the shot shows that speaker's face with a visible
  mouth, framed so the mouth is on screen. If the speaker is off-screen,
  back-to-camera, or in another timeline, mark the line VO or narration in
  the script. Never present an off-screen line as on-screen dialogue.
- **Voice lock:** each character has exactly one voice (TTS voice name or
  actor). Check the voice assignment against the casting sheet before any
  audio is rendered. A line rendered in the wrong character's voice is a
  REJECT at this stage, not at review.
- **First-clip test (one clip per speaker):** animate one clip per speaker
  before animating the rest. With sound on and the frame visible, confirm
  the voice belongs to the person whose mouth is moving. Measure mouth-region
  motion while that speaker's voice plays (mouth-region mean-abs-diff,
  first vs last frame of the speaking span). A still mouth under a playing
  voice is a REJECT. If two characters share a shot, the active speaker's
  mouth moves and the other's stays closed or neutral.
- **Assembly gate:** spot-check every dialogue shot the same way. No CLEAR
  carries forward from the first-clip test; the assembly check is independent.

### 2. Pacing check

A shot must earn its length with a visual beat, and a line must fit its shot.

- **At script stage (budget before keyframes):** budget each shot from its
  dialogue — 2.5 words per second plus 0.5 seconds of slack. A shot carrying
  more words than fit is a REJECT before animation: trim the line or split
  the shot.
- **Shot-length bar:** no dialogue shot runs longer than its line plus one
  visual beat without a camera move, a cutaway, or a new action. A static
  hold with a long line fails.
- **At rough cut:** mean and median shot length against the line's bar, and
  every shot must contain a visual beat — a movement, a reveal, a reaction.
  A shot with zero visual beats is a REJECT.
- **Record the numbers:** shot durations, words per shot, beats per shot.
  A pacing verdict with no numbers is a sign-off, not a check.

### 3. Exposition / plot-clarity check — the cold-viewer test

A fresh viewer must be able to say what is going on without reading the script.

- **At shot-list lock (on paper):** write the episode's dramatic question in
  one sentence, and the answer the viewer must be able to state after
  watching — who is speaking, what happened, what changed, what is at stake.
  If the shot list does not show the answer, add exposition before animating.
- **Rules:** the dramatic question appears in the first two shots. Every
  named character is introduced visually with name and role clear. No plot
  beat depends on information that lives only in the script — if the viewer
  needs the script to understand it, it is not on screen.
- **Rough-cut gate (keyframes plus draft audio, before final assembly):**
  give the cut to someone who has not read the script — another agent
  thread, or the reviewer. They state who is speaking in each scene, what
  happened, what changed, and what is at stake. Any "I don't know" is a
  REJECT with the missing beat named.
- **Final review:** the assembly review re-runs this test independently.

## Where the checks slot into the pipeline

1. **Shot-list lock** — Check 1 attribution on paper, Check 2 speech budget,
   Check 3 dramatic question plus cold-viewer brief. Nothing animates until
   these pass.
2. **First-clip test** — one clip per speaker: Check 1 mouth motion and voice
   match, Check 2 timing. Animate the rest only after these pass.
3. **Rough-cut gate** — keyframes plus draft audio: Check 3 cold-viewer test.
   Fix exposition before final assembly.
4. **Assembly gate** — the existing review step re-runs all three checks on
   the assembled episode. No CLEAR carries forward from the pre-assembly
   gates.

## When NOT to use this skill

| Situation | Use instead |
|---|---|
| Silent video, no dialogue | Pacing and visual-clarity parts of this skill only; speaker/mouth checks do not apply |
| Full-episode review after assembly | The line's own review step (cartoon review, M&D review, Come Town review) |
| Narration wording, voiceover text pacing | `narration-audit`, `narration-pacing-audit` |
| Designing the numeric gates themselves | `gating` — anchor plus known-bad plus what-it-cannot-catch |
| Cutting the final assembly | This skill runs before assembly, not during it |

## Earned exceptions

- **A deliberate still-face beat** (a character listening in silence, a
  reaction hold) is exempt from the mouth-motion gate only when no voice
  plays over it and the shot is marked as a reaction beat in the shot list.
  Banned when a voice plays over the still face.
- **A long single-take shot** is exempt from the shot-length bar only when it
  contains a continuous visual beat — camera move, action, or reveal —
  throughout. Banned when it is a static hold.

## When to abandon the procedure mid-run

If the source material has no dialogue script (improvised audio) or the
footage is archival and cannot be re-shot, the pre-assembly gates cannot
apply. Run the post-assembly review instead and log the checks as
not-applicable with the reason. Do not force the gates onto footage they
cannot change.

## Common failure modes

- **Voice plays, mouth still** → the clip was animated from a still with no
  mouth pass. Reject the clip: re-animate with mouth motion, or cut to a
  reaction shot while the line plays.
- **Voice belongs to the wrong person** → TTS voice assignment wrong, or the
  shot is framed on the listener. Re-assign the voice, or reframe the shot
  onto the speaker.
- **Shot runs long with no beat** → line too long for the shot, or no visual
  action scripted. Trim the line, or add a beat or cutaway.
- **Cold viewer cannot say what is going on** → exposition lives in the
  script, not on screen. Add a line, a visual tell, or an establishing beat.
- **Gate passes but the episode still reads as a slideshow** → the motion
  gate measures frame change, not perceived motion. Supplement with viewed
  start-vs-end frames; see `gating` for the cannot-catch rule.
- **Freeze-gate passes a known-bad still** → a localised motion (a puff, a
  tremble) can carry a global MAD number. Verify warps and motion with
  same-second cross-version diff-maps plus tight-box phase correlation, not
  the global gate alone.

## Verification

Record PASS or REJECT per shot in a check file next to the review (for
example `PRE-ASSEMBLY-CHECKS.md`), with the evidence attached: mouth-region
MAD numbers per dialogue shot, words-per-shot budgets, and the cold-viewer
statement in their own words. Verify by reading the check file back: every
PASS must name its evidence.

**Bad success:** a check file that says PASS for every shot with no per-shot
evidence — no mouth numbers, no budgets, no cold-viewer statement. That is a
sign-off, not a check. Reject it and re-run the gates.

## Diagnosed failures

- **Diagnosed 2026-12-11, Cold Transmission S1E1 v2:** built and reviewed
  CLEAR TO POST, then Gabe's own viewer review caught four regressions:
  (1) voices over still mouths, (2) speaker/mouth mismatch, (3) slow pacing
  and over-long shots, (4) plot not obvious, thin exposition. All four
  should have been caught before the 18 clips were animated and assembled.
  Outcome: this skill was created; the v2 posts were held pending fixes.
  This is the failure the skill exists to prevent.
- **Diagnosed 2026-12-11, Lady & Friends Ep2 v14:** the 3-or-higher MAD
  freeze-gate read known-bad v14 S13 as 13.42 / 7.04 / 4.58 — puff motion
  carried it, and the gate passed a frozen shot. Outcome: warp verification
  now uses same-second cross-version diff-maps plus tight-box phase
  correlation.

## Per-line adoption

Each production line adapts this skill to its own pipeline and records the
adaptation in its own docs. The shared gates do not change; the line decides
the numbers, the voices, and the shot-length bar. The line skills live
beside this one in the `ai-series` set (`skillz/ai-series/`); the set map
is in that folder's `README.md`.

- **Cold Transmission (photorealistic dialogue drama):** applies this parent
  skill directly — no line-specific skill yet. TTS voices per character,
  10-second shots, cold-viewer test on keyframes plus draft audio.
- **Maya & Daniel (drama, Flow / SCE):** `checking-prebuild-drama` — one
  skill, Checks A/B/C with the M&D numbers (mouth-band MAD 2x the per-take
  still-window floor, F0 cross-check, fitted time words / 2.5 + 0.5s,
  four-question cold read). Slots into the shot checklist as §16/17/18.
- **Lady & Friends (silent cartoon):** speaker/mouth checks do not apply.
  Pacing and visual-clarity checks apply with the line's motion gates:
  `cartoon-shot-motion-gate` (per-shot MOVING/FROZEN), `cartoon-pacing-gate`
  (shot-length table on the spec), `cartoon-exposition-gate` (cold-viewer
  story legibility, twice). The line's adaptation doc is
  `mock-episode/pipeline/catching-defects-early-CARTOON-ADAPTATION.md`.
- **Come Town (podcast clips, pencil animation):** podcast audio is fixed;
  the checks apply to the animation — the animated character on screen must
  be the one speaking, and the shot must carry the line's beat.
  `checking-speaker-attribution`, `checking-clip-pacing`,
  `checking-story-clarity` — all three run at cut verification and gate
  keyframe generation.
