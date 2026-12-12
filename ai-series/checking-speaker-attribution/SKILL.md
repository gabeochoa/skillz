---
name: checking-speaker-attribution
description: >-
  Verifies, before any keyframe is drawn, that every spoken line in a podcast
  audio cut is attributed to the right character and that the shot plan puts
  that character's face on screen while they speak. Use when verifying an
  audio cut for an animated podcast clip, when building a shot plan from a
  transcript, when a cut has overlapping speech, quoted voices, or several
  speakers, and when asking whether the voice on screen belongs to the face
  on screen.
metadata:
  version: 1.0.0
---

# Checking speaker attribution

A voice playing over the wrong face is a regression that should never reach
assembly. This check runs at the cut-verification stage, before keyframes,
and gates keyframe generation: no keyframe is drawn until the speaker map is
complete and every line has a face.

## When NOT to use this skill

| Situation | Use |
|---|---|
| Single-speaker monologue, one character on screen throughout | A one-line confirmation, not this procedure — attribution is trivial |
| Post-build review of assembled footage | parsing-video review gates (audio correlation, seams, motion, subtitles) |
| Music-only or sound-effects-only material | No speakers to attribute |
| Deciding which bit to animate at all | checking-story-clarity owns the cold-listener test |

## Procedure

Work in this order. The speaker map lives in the cut NOTE, next to the
transcript, and the shot plan carries it forward.

**1. Build the line table from the verified cut.** Re-transcribe the cut file
itself (faster-whisper, word times on) and build one row per spoken line:
line text, start, end, speaker, confidence (high / low), evidence. Evidence
is one of: the episode's published transcript (podscripts, NPR transcript,
wiki transcript), per-line median pitch (F0) against anchors measured from
the episode, or dialogue logic (who would say this, who is being answered).
A row with no evidence is unresolved, not low-confidence.

**2. Flag the three hard cases explicitly.** They are the cases this check
exists for, and silence about them is a fail.

- **Overlapping speech.** Two word-streams in the same window (crosstalk,
  interjections). Mark the region, name the dominant speaker, and decide:
  cut the overlap out of the clip, or assign the shot to the dominant
  speaker and mark the other voice off-screen. Never leave an overlap
  unassigned.
- **One voice, two characters.** A narrator voicing a quoted character
  (Sedaris voicing Snowball, a DM voicing an NPC). The quoted voice gets its
  own chip and its own face, even though the audio is one person. A map that
  chips the whole bit as the narrator fails.
- **Low-confidence attributions.** Pitch ranges overlap heavily (Nick and
  Adam in Cum Town Ep. 68), or the attribution rests on dialogue logic with
  F0 not decisive. Mark them low-confidence in the NOTE and say what the call
  rests on. A low-confidence call recorded honestly passes; an uncertain call
  recorded as certain fails.

**3. Map every line to a face.** In the shot plan, for each shot, list which
lines play and which character's face is prominent on screen. The rule: the
speaking character's face is visible and prominent while their line plays.
Exceptions must be marked in the plan, not discovered later: a reaction
shot (the listener's face while the speaker talks off-screen) or a voiceover
beat (narration with no speaker on screen) is a deliberate choice and is
labelled VO or REACTION in the plan. An unlabelled line with no face on
screen fails.

**4. Gate keyframes on the map.** Keyframe generation starts only when the
map has zero unresolved attributions and every line has a face (or a labelled
VO / REACTION exception). If a line cannot be attributed, the cut is
re-verified or the line is cut — the build does not proceed around it.

## The three obligations

Every run of this check owes these, per the gating convention.

**1. An anchor outside the pipeline.** The episode's published transcript
from a real source (podscripts, NPR transcript, wiki transcript page), plus
F0 anchors measured from the episode audio itself (for example Griffin DM
124 Hz, scavenger voice 205–256 Hz in TAZ Balance Ep. 5). The cut
re-transcription is the second anchor: it is measured from the cut file, not
copied from the plan.

**2. A known-bad it demonstrably rejects.** Run the check against each of
these and confirm red:

- **Tall Man crosstalk (TAZ Providence Ep. 2, cut-time ~5.0–8.7s).** The real
  episode has overlapping speech there. A speaker map that assigns the
  interjection to the wrong speaker, or a shot plan that shows the Tall Man's
  face while Minutia interjects, must go red. Diagnosed Dec 11, 2026: the
  v1 assembly carried the crosstalk and the v2 fix cut 3.89s of it — the
  check's job is to force that decision pre-build, not at review.
- **Sedaris Snowball quote (Santaland Diaries, cut-time 23.43–25.87).**
  Sedaris voices Snowball's line "I'd follow you to Santa's house any day,
  Crumpet." A map that chips the whole bit CRUMPET must go red; the quoted
  line needs the SNOWBALL amber chip and Snowball's face on screen.
- **Zero L4/L6/L8 (TAZ Balance Ep. 5).** Taako's and Magnus's lines rest on
  dialogue logic plus the wiki transcript, F0 not decisive. A map that
  records them as high-confidence must go red; they pass only marked
  low-confidence with the reasoning stated.

**3. A written statement of what it cannot catch.** This check verifies the
PLAN: which speaker each line belongs to, and which face is on screen for
it. It cannot catch a generated clip where the character's mouth moves on
the wrong line, or a face that drifts into another character mid-clip —
that is the post-build review's job (view the frames, check the seams). It
cannot resolve a voice that genuinely sounds like another character; it can
only flag the ambiguity. It cannot attribute a line whose speaker is
unknowable from the audio (crowd voices, an unidentified guest).

## Common failure modes

- **F0 ranges overlap, so the pitch check says nothing.** Signal: two
  speakers' median F0 within ~20 Hz. Mitigation: fall back to dialogue
  logic plus the published transcript, mark low-confidence, and let the
  both-humans-in-frame staging carry the ambiguity — never force a pitch
  call the data does not support.
- **Overlapping speech left unassigned.** Signal: two word-streams in the
  same window in the re-transcription. Mitigation: cut the overlap or assign
  the shot to the dominant speaker with the other voice marked off-screen.
- **One voice, two characters, one chip.** Signal: quoted speech inside a
  narration. Mitigation: separate chip and separate face for the quoted
  voice.
- **Shot plan shows the wrong face.** Signal: a line's shot lists a
  different character as the prominent face. Mitigation: reframe the shot or
  reassign the line to a shot where its speaker is on screen.
- **Speaker map copied from the episode wiki without checking the cut.**
  Signal: the map's line times do not match the cut re-transcription.
  Mitigation: the map is built from the cut file, never from the episode
  transcript alone — the transcript is the anchor, the cut is the ground
  truth.

## Verification

The cut NOTE contains a speaker map table: every line, its speaker, its
confidence, its evidence, and its shot with the face on screen. Read it
back: every line has a face or a labelled VO / REACTION exception, and there
are zero unresolved attributions.

What a **bad success** looks like: a speaker map that lists every line as
the same speaker with no flags and no low-confidence calls. It passes
inspection while having done no attribution work — if the map has no
hard cases at all on a multi-speaker cut, the check was not run.

## When to abandon the procedure mid-run

If the cut's speakers cannot be attributed even after the published
transcript, F0, and dialogue logic have all been tried — for example a
crowd scene where no voice is separable — stop attributing and cut the
unattributable lines out of the clip. Continuing to guess speakers
manufactures the exact regression this check exists to catch.
