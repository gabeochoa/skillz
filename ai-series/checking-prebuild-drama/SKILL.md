---
name: checking-prebuild-drama
description: "Catches talking-mouth, pacing and plot-clarity faults in a serialized live-action drama before the full build is assembled. Use when reviewing a script, measuring a generated take, or judging an assembled cut: speaker and mouth attribution, shot-length pacing, and fresh-viewer exposition checks."
metadata:
  version: 1.0.0
---

# Checking Prebuild Drama

M&D line instantiation of the canonical shared skill
`catching-dialogue-video-defects-early` (same three checks, same gates).
This file carries the M&D numbers, voices, and tooling; the line adaptation
— where the checks slot into the M&D pipeline — lives in
`pipeline/catching-dialogue-defects-adaptation.md`.

Three checks that catch the faults a viewer catches first — a voice that does
not belong to the mouth on screen, a shot that drags, a plot a fresh viewer
cannot follow — and catch them EARLY: at script stage and at take-measurement
stage, before any take is wired into an assembly. A fault caught at assembly
review has already cost a generation, a review, and a rebuild.

## When this skill runs

| Stage | Checks | Gate |
|---|---|---|
| Script stage, BEFORE any generation is dispatched | C — exposition / plot clarity | Blocks dispatch if it fails |
| Take measurement, BEFORE banking | A — speaker/mouth attribution; B — pacing | A failing take is REJECTED, same as a voice-lock fail; never wired into a composite |
| Assembly review (fresh adversarial review) | A + B + C re-checked on the assembled cut | A failing gate blocks CLEAR TO POST |

Each check owes the gating triple: (1) an anchor outside the pipeline, (2) a
known-bad it demonstrably rejects, (3) a written statement of what it can't
catch. No numeric threshold without a measured noise floor — measure the floor
per take, never assume it.

## Check A — speaker/mouth attribution

**The rule:** the voice owner is the on-camera person whose mouth moves. A
voice with no on-camera speaker is acceptable ONLY when the script marks it
off-camera or narration AND no on-camera mouth moves during it. Radio lines
show the radio. Narration means still mouths.

### Procedure

1. Get word timestamps from the Whisper transcript (base AND small; venv
   `~/.tmp-whisper-venv`, faster-whisper 1.2.1 — wrap
   `faster_whisper.audio.av.open` to drop the `metadata_errors` kwarg, which
   the installed av 19.0.2 rejects).
2. For each dialogue line, extract frames at the line's start, middle, and
   end. Output seeking ONLY (`-ss` after `-i`); never frame-number access.
3. Identify the speaker's mouth band from the cast-lock face box on the viewed
   frames: the lower third of the face box. Measure frame-to-frame
   mean-abs-diff (MAD) inside the mouth band during the line.
4. Measure the noise floor from a known-still window of the SAME take — the
   silent hold after dialogue, or a reaction shot where the listener is silent.
   The floor is encode noise plus shimmer, measured, not assumed.
5. **Pass bar:** mouth-band MAD during the line exceeds the still-window floor
   by 2x. Calibrate the 2x factor against the known-bad and known-still below;
   if the first three measured takes disagree with it, re-derive it and record
   the new factor here.
6. Check the OTHER on-camera person's mouth during the same line. A listener
   whose mouth moves while the speaker's line plays is a mismatch — unless the
   listener's movement is a scripted reaction (gasp, interjection) written in
   the script.
7. Cross-check with F0: the line's per-line median F0 must sit in the
   speaker's band (voice-lock gate). A line in the wrong band PLUS a moving
   mouth on a different person confirms the mismatch from both sides.

### Anchor, known-bad, can't-catch

- **Anchor:** the script JSON (who speaks each line) + the locked cast
  reference (whose face is whose).
- **Known-bad it rejects:** S1E10 Run A unit 2, Dec 11, 2026 — Daniel's line
  (0.00–0.86 s) plays over an EMPTY room; Daniel enters at ~1.0 s. Voice
  present, speaker invisible. This check rejects that take on attribution
  alone, before any voice measurement.
- **What it can't catch:** a mouth that moves out of sync with the words
  (lips moving on the wrong syllables) — MAD measures movement, not sync.
  Word-level sync needs viewed frames at the line's syllable beats; sample
  them when the take is a close-up.

### Earned exception

The reaction-shot exception (Nov 2, 2026): a line may play over a
listener-reaction shot IF the speaker's face cannot be generated — and then
the listener's mouth must be STILL. A moving listener mouth during a
reaction-shot line is a fail, not an exception.

## Check B — pacing

**The rule:** shot lengths fit their lines. No slow holds, no overlong shots,
no dead air. Faster means tighter pacing BETWEEN beats, not more cuts INSIDE a
beat.

### Procedure

1. From the script JSON, per shot: count the words, fit the time as
   `words / 2.5 + 0.5 s` (the producer's fitSpeech rule: 2.5 words/sec plus
   0.5 s slack). That is the shot's fitted time.
2. From the take: shot duration (first frame to last frame of the beat),
   dialogue end time, and motion across the shot (consecutive-frame MAD; a
   shot with motion above the noise floor in under 5% of its frames is a
   still). Supplement any push-in or zoom with a start-vs-end frame view:
   identical poses at start and end mean a zoom, not motion — do not call a
   push-in shot "moving" on the gate alone.
3. **Flags:**
   - Shot duration over 1.5x its fitted time AND motion in under 20% of the
     shot — OVERLONG.
   - Over 2 s of silence after the last line with no motion — SLOW HOLD /
     dead air (scenes start on the action; cut the standing head).
   - Inter-line gap over 1.5 s with no motion — tighten.
   - Episode runtime over target (75–90 s for The Block) — overage accepted
     only when every beat earns it (approved S1E9 v3, 99.9 s, is the
     precedent); an overlong episode with a flagged shot is a fail.
4. Distinguish scripted holds from dead air: a hold the script WRITES
   ("holds it a beat too long", "hold on Daniel's face") is a beat, not a
   fault — but it still needs motion or a changing face across it. A hold
   with identical poses start to end is a still, scripted or not.

### Anchor, known-bad, can't-catch

- **Anchor:** the script JSON (words per shot) + the fitted-time rule above.
- **Known-bads it rejects:** Ep2 v14 (Dec 11, 2026 review) — 7 of 14 shots
  frozen or slideshow, 22 s (31%) of the episode; Ep3 v19 — about 20 s of
  literally still frames across 5 shots. Both fail on the still-frame rule
  before any judgment call.
- **What it can't catch:** a shot that moves but drags emotionally (motion
  without progress) — the gate measures movement, not tension. A take that
  passes the numbers but feels slow needs a human eye on the beat, not a
  tighter threshold.

## Check C — exposition / plot clarity

**The rule:** a fresh viewer can state the premise, the characters, and what's
at stake — from the script alone at script stage, and from the cut alone at
assembly review.

### Procedure

1. At script stage, BEFORE dispatch: give the script JSON and the episode
   prompt to a reader with NO prior briefing (in practice: a fresh subagent
   with only the script, told to answer cold). Ask four questions:
   1. The premise, in one sentence.
   2. Each on-screen character: name, and what they want in THIS episode.
   3. What's at stake — what happens if the protagonist fails or walks away.
   4. What changed by the end — what is different from the first scene.
2. **Pass bar:** all four answered correctly against the script's intent (the
   script's own logline plus the character wants as written in the bible or
   plan). Any miss or wrong answer is a FAIL.
3. On a fail, add or strengthen an exposition beat: ONE line, in character,
   stating the situation plainly, on camera, placed after a greeting or
   small-talk beat (never cold, never a monologue) and before the episode's
   midpoint. Do not fix it with a title card or a narration dump.
4. At assembly review, ask the same four questions of the CUT: watch once,
   no script, no briefing. A fresh viewer must answer them from the cut
   alone. A cut that needs the script to be understood fails.

### Anchor, known-bad, can't-catch

- **Anchor:** the script's own logline + the bible's character wants — the
  answers are graded against what the script MEANT to say, not against what
  the reader guessed.
- **Known-bad it rejects:** Cold Transmission S1E1 v2 (Dec 11, 2026) — Gabe's
  own review: a fresh viewer cannot say what's going on. For The Block: the
  S1E9 user-cut v1 (Dec 3, 2026) — cliffhanger missing, B-plot staged in the
  wrong place; a fresh viewer could not state the stakes.
- **What it can't catch:** a viewer who understands the plot but doesn't care
  — clarity is not stakes. A clear episode with no confrontation or reveal
  still fails the drama gate; that is a different check's job.

## Applicability boundary

### When NOT to use this skill

| Situation | What owns it instead |
|---|---|
| Checking a single still image or a poster | The cast-lock / face check in the shot checklist §5 and §13 |
| Measuring voice pitch or accent | The voice-lock gate (§15 in the dispatch spec) — Check A cross-checks it, it does not replace it |
| Judging whether a cut is ready to post | The fresh adversarial review per `pipeline/REVIEW.md` — these checks feed it, they are not the verdict |
| A montage, trailer, or recap with no dialogue | Check A does not apply (no speakers); Check B applies to pacing only |
| A silent scene with no lines by design | Check A does not apply; Check B's dead-air rule still applies to the hold |

### Earned exceptions

- **Mouth check, narration:** a narrated line over still mouths is PASS when
  the script marks it narration. Earned when the narration is written in the
  script as narration; a line that merely happens to play over a still mouth
  is not narration.
- **Pacing, scripted hold:** a hold the script writes is a beat, not dead air.
  Earned when the hold has motion or a changing face across it; identical
  poses start to end void the exception.
- **Exposition, serial regulars:** an episode mid-season may rely on
  established premise from earlier episodes. Earned when the four questions
  are answerable from THIS episode plus the immediately preceding one — never
  from the whole season bible alone.

### When to abandon it mid-run

- The take's audio has no word timestamps (transcript failed) — Check A cannot
  run; do not guess the line windows from the SRT. Fix the transcript first.
- The script JSON and the cut disagree on scene order — Check C's grading
  anchor is broken. Reconcile the script to the cut before judging clarity.

## Common failure modes

- **Transcript word times missing (words stored without timestamps) →**
  faster-whisper was run without `word_timestamps=True`. Re-run with it on;
  the Dec 4 S1E11 transcripts store words as `{'w', 't'}` with no end times,
  and scripts expecting `start`/`end` keys KeyError on them.
- **Mouth MAD high on a still mouth →** the face box drifted (camera moved or
  the subject walked) and the band is measuring background motion, not the
  mouth. Re-derive the face box from the viewed frames at the line's start,
  middle, and end; if the box moves, the mouth check is invalid for that take
  and the take needs viewed-frame judgment instead.
- **Whisper hallucinates dialogue in a silent stretch →** near-silent room
  tone (base/tiny hallucinate on it; small usually does not). Adjudicate
  acoustically: RMS and pitch strength in the window — speech sits in the
  -30s dB range with voicing; room tone sits near -48 dB with pitch strength
  near 0. (S1E10 unit 3, Dec 11, 2026: base hallucinated a line in the
  quietest stretch of the file; acoustics overturned it.)
- **A cut passes all three checks and still feels dead →** the checks measure
  attribution, movement, and clarity — not tension. That is the drama gate's
  job (checklist §14), not a sign to tighten these thresholds.

## Verification

- After running all three checks on a take, write the gate table (one row per
  check, PASS/FAIL, with the frame or transcript evidence) into the take's
  measurement dir. A check with no evidence file is not a pass.
- Re-run Check C on the assembled cut with a reader who has not seen the
  script: four questions, four answers, recorded verbatim.
- **Bad success:** a gate table that says PASS on Check A because the mouth
  MAD exceeded the floor — while the face box was drawn on the WRONG person.
  The F0 cross-check is the backstop: if the line's F0 band and the moving
  mouth belong to different characters, the pass is void.

## Diagnosed failures, with outcomes labelled

- Diagnosed Dec 11, 2026, on S1E10 Run A unit 2: Daniel's line played over
  an empty room and the take's measurement caught it only as an "opening
  fail" — there was no attribution gate to name it. Outcome: the take was
  REJECTED anyway (§15 voice fail + opening fail), but the attribution fault
  had no check of its own. This skill adds it.
- Diagnosed Dec 11, 2026, on Ep2 v14 and Ep3 v19 (fresh independent
  episode-level reviews): both episodes reached review with 20–31% frozen or
  still footage — the motion gate had passed push-ins as "moving" and no
  per-shot fitted-time check existed. Outcome: both NOT CLEAR, neither posts
  as-is; the fix is editorial (warp motion in, trim frozen holds) plus this
  skill's Check B at take measurement.
- Diagnosed Dec 11, 2026, on Cold Transmission S1E1 v2: Gabe's own review
  caught four regressions (still mouths, speaker/mouth mismatch, pacing,
  plot opacity) only after the full build was assembled. Outcome: the episode
  needed rework after assembly; this skill moves all four checks to
  pre-assembly stages.
