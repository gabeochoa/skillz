---
name: checking-clip-pacing
description: >-
  Verifies, before any keyframe is drawn, that a podcast clip's shot split
  fits the material it carries: each shot's duration against its dialogue,
  a visual beat every few seconds, the hook inside the first three seconds,
  and no dead air or stretched slowdown. Use when splitting a verified audio
  cut into shots, when a shot plan stretches a short source over long lines,
  when a cut has pauses or laughter gaps, and when asking whether a clip
  will read as moving video or as a slideshow.
metadata:
  version: 1.0.0
---

# Checking clip pacing

Pacing is decided in the shot plan, not in the edit. A clip assembled from
shots that were never fitted to their lines cannot be paced after the fact —
slowing a clip down to fill its lines reads dreamy, and a long shot with one
beat reads frozen. This check runs at the cut-verification stage, before
keyframes, and gates keyframe generation: no keyframe is drawn until the
shot plan's durations fit the material.

## When NOT to use this skill

| Situation | Use |
|---|---|
| Single-shot clip with nothing to split | The hook and dead-air rules only; the per-shot table is trivial |
| Post-build review of assembled footage | parsing-video review gates (motion gate, first-last MAD, viewed frames) |
| A deliberate long pause that IS the joke | Mark it as an explicit beat in the plan; the check passes a named beat |
| Deciding which bit to animate at all | checking-story-clarity owns the cold-listener test |

## Procedure

Work from the cut NOTE's line times — measured, never guessed. The pacing
table lives in the NOTE next to the transcript, and the shot plan carries it
forward.

**1. Build the pacing table.** One row per shot: shot, lines it carries,
line start and end (cut-relative), shot duration, words in the shot,
words-per-second, and the visual beats planned for the shot (pose change,
new angle, new character, action, reaction). The shot durations must sum to
the cut length plus the end card — nothing else.

**2. Check the four rules.** A row that breaks one fails the plan.

- **No stretched slowdown.** Planned duration divided by source-clip
  duration must stay at or below 1.15. Above that, the motion reads dreamy
  instead of deliberate. Fix by splitting the shot into two angles (the
  Sedaris S3 fix) or by shortening the line coverage — never by slowing the
  clip further.
- **A beat every ~3 seconds.** Each shot needs a visual beat at least every
  ~3s of its duration: a pose change, an expression change, a new angle, a
  new character entering, an action landing. A shot longer than ~10s with a
  single beat fails — split it.
- **Hook inside the first 3 seconds.** The first shot opens on the strongest
  visual beat of the bit (the crowd, the confrontation, the thing the first
  line is about), with the first line on screen by t=1.0. A plan that opens
  on setup and saves the beat for later fails — move the beat to the front
  and let the setup follow.
- **No dead air.** Any gap between lines longer than ~1.5s (laughter,
  pause, breath) is assigned an explicit beat in the plan: a hold/reaction
  beat, a crowd reaction, a slow push-in on a face. A gap with no assigned
  beat fails — it will read as the video stopping.

**3. Check the totals.** Total shot time equals cut length. No shot is
longer than ~10s unless its beat count justifies it (a 10s shot needs at
least three beats). The end card is 2s and silent — it is not pacing, and
it does not count toward any shot.

**4. Gate keyframes on the table.** Keyframe generation starts only when
every row passes all four rules. A row that fails is re-split or re-planned
before any keyframe is drawn.

## The three obligations

Every run of this check owes these, per the gating convention.

**1. An anchor outside the pipeline.** The cut's own word times, measured
by re-transcribing the cut file — not the durations the plan wishes the
lines had. Plus the series' measured pacing bar: a beat every ~3s, shots
at or under ~10s, hook in the first 3s. Plus the source clips' real
durations: an 8s source stretched to cover 11.4s of lines is a 1.44x
slowdown, and that number is the anchor, not an opinion.

**2. A known-bad it demonstrably rejects.** Run the check against each of
these and confirm red:

- **Tall Man v1 S1 (TAZ Providence Ep. 2).** The shot was slowed 1.3645x
  to fill its lines and read as a dreamy push-in. A shot plan with a
  slowdown above 1.15 must go red. Diagnosed Dec 11, 2026: the v2 fix ran
  the shot at natural speed — the check's job is to force that decision
  pre-build.
- **Sedaris S3 (Santaland Diaries, Snowball bit).** 11.4s of lines against a
  7.93s source. A plan that would need a 1.44x slowdown must go red; the
  fix that passed was splitting the shot into two angles (S3a plus a
  punch-in crop as S3b).
- **Magic Turkey laughter gap (Hello From the Magic Tavern S1E91,
  cut-time 31.40–36.13).** 4.73s of pure audience laughter with no subtitle.
  A plan that leaves the gap with no assigned beat must go red; the fix is
  marking it an explicit hold/reaction beat in the plan.

**3. A written statement of what it cannot catch.** This check verifies the
PLAN's timing: durations, beats per shot, hook placement, gaps. It cannot
catch a generated clip that is technically within duration but reads slow
because the character does not move — that is the post-build motion gate's
job (view the frames, check first-last MAD, confirm real pose change). It
cannot judge whether a hook is good, only whether one is named inside the
first 3s. It cannot catch a beat that is planned but never actually drawn
in the keyframe — the keyframe review catches that.

## Common failure modes

- **Slowdown creep.** Signal: planned duration divided by source duration
  above 1.15. Mitigation: split the shot into two angles or shorten the
  line coverage.
- **Dead air.** Signal: a gap over ~1.5s with no assigned beat.
  Mitigation: assign a reaction beat or trim the gap.
- **Hook late.** Signal: first visual beat after 3s. Mitigation: open on
  the strongest beat, move setup later.
- **Shot too long.** Signal: a shot over ~10s with one beat. Mitigation:
  split it.
- **Pacing table copied from the source-clip durations.** Signal: every
  shot is exactly 8s because the source clips are 8s. Mitigation: rebuild
  the table from the line times — the lines decide the durations, not the
  source clips.
- **Laughter or applause treated as silence.** Signal: a gap in the word
  times with no beat assigned. Mitigation: mark it as a hold/reaction beat
  with the audience or the characters reacting, or cut it.

## Verification

The shot plan lists per-shot durations, words, words-per-second, and beats,
and the durations sum to the cut length plus the 2s end card. Read it back:
every row passes all four rules, and there is no gap over ~1.5s without an
assigned beat.

What a **bad success** looks like: a pacing table where every shot is
exactly the source-clip length and every beat column says "push-in". It
passes inspection while the pacing was never fitted to the material — if
the table's durations do not vary with the lines, the check was not run.

## When to abandon the procedure mid-run

If the material itself is one unbroken monologue with no natural beat
points — a single 40s rant with no pauses, no reactions, no scene change —
stop splitting and treat the clip as one sustained shot with a moving
camera and changing expressions as the beats. Forcing a shot split onto
material that has none manufactures cuts the story does not support.
