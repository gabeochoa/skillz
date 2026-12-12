---
name: checking-story-clarity
description: >-
  Verifies, before any keyframe is drawn, that a cold listener and viewer
  can follow a podcast clip's story from the cut audio and the planned
  visuals alone: who is who, what happens, what is at stake, and why the
  punchline lands, with no outside knowledge required. Use when verifying an
  audio cut for an animated podcast clip, when a bit depends on episode
  context or narration outside the cut, when a shot plan assumes the viewer
  already knows the characters, and when asking whether a fresh viewer can
  say what is going on.
metadata:
  version: 1.0.0
---

# Checking story clarity

A clip that only makes sense to people who already heard the episode is a
clip for the existing fans, not for a new viewer. The plot must be obvious
cold: who is who, what is happening, what is at stake, and why the punchline
lands — all from the cut audio and the planned visuals, nothing else. This
check runs at the cut-verification stage, before keyframes, and gates
keyframe generation: no keyframe is drawn until the cold summary works.

## When NOT to use this skill

| Situation | Use |
|---|---|
| A bit that is deliberately context-free (a pure sound gag, a one-liner that needs no setup) | The check reduces to "the punchline is in the cut" — a one-line confirmation |
| Post-build review of assembled footage | parsing-video review gates (view the frames, check the seams) |
| Deciding which speaker a line belongs to | checking-speaker-attribution owns the speaker map |
| Fitting shot durations to the lines | checking-clip-pacing owns the pacing table |

## Procedure

Work from the cut transcript and the shot plan only — never from the
episode wiki, the show's backstory, or your own memory of the episode. The
cold summary lives in the cut NOTE, and the shot plan carries it forward.

**1. Write the cold summary.** One paragraph, from ONLY the cut audio and
the shot plan: who is on screen, where they are, what happens in order,
what is at stake, and what the punchline is. If a sentence in the summary
needs a fact that is not in the cut or the plan, mark it — that is an
outside-knowledge item, and the check has found work to do.

**2. Answer the four questions.** Each one must be answerable from the
summary alone.

- Can you name each character on screen and what they want?
- Can you say what happened, in order?
- Can you say why the punchline is funny or surprising?
- Is anything in your answers supplied only by knowledge outside the cut
  (episode context, a running joke, a character's backstory, narration that
  sits outside the cut)?

**3. Close every outside-knowledge item.** Each one gets one of two
resolutions, recorded in the NOTE: supply it visually (a setup shot that
shows it — the scene, the object, the relationship) or cut it from the
plan (drop the line that needs it, pick a different beat). An item with
neither resolution fails the check. The setup beat belongs in the first
shot or the first 3 seconds — the viewer must know where they are before
the joke starts.

**4. Gate keyframes on the summary.** Keyframe generation starts only when
the four questions are answered and every outside-knowledge item is closed.
If the bit cannot be made clear cold, the bit is the wrong bit — pick
another one rather than building a clip that needs a footnote.

## The three obligations

Every run of this check owes these, per the gating convention.

**1. An anchor outside the pipeline.** The cut transcript itself — the only
ground truth for what a cold listener hears — plus the shot plan, the only
thing a cold viewer sees. The episode's published transcript is the second
anchor, used negatively: it shows what is in the episode but NOT in the
cut, which is exactly the outside knowledge the check must catch.

**2. A known-bad it demonstrably rejects.** Run the check against each of
these and confirm red:

- **Zero S1 (TAZ Balance Ep. 5).** Griffin's narration sits OUTSIDE the
  cut, and it carries the setup (who the scavengers are, why there is a
  caged orc boy). A plan that assumes the listener knows the setup from
  narration must go red. Diagnosed Dec 11, 2026: the fix is S1 showing the
  setup visually — four scavengers, cart, caged orc boy, Magnus rushing
  in — so a cold viewer sees it before a word of the argument lands.
- **Sedaris "Twenty-two thousand people" (Santaland Diaries).** The bit
  never names Crumpet. A plan that assumes the listener knows the speaker
  is Crumpet the elf must go red; the fix is the visuals establishing
  Crumpet (green hat and tunic, Santaland setting, the crowd) in the first
  shot.
- **Stav Bot opening (Cum Town Ep. 68).** The first line is "You've been
  eating fava beans?" A plan with no visual establishing the iPad and
  Stavros on it must go red — the joke needs the tablet on screen before
  the line lands.

**3. A written statement of what it cannot catch.** This check verifies the
PLAN: whether the story is followable cold from the cut plus the planned
visuals. It cannot catch a joke that requires fandom knowledge — it can
flag the running gag, but it cannot supply the context; the fix is to pick
a different bit or accept the narrower audience. It cannot catch a cold
summary written by someone who already knows the episode — the author must
write it from the transcript and plan only, and where possible a second
person reads it cold. It cannot judge whether the story is good, only
whether it is followable.

## Common failure modes

- **Setup missing.** Signal: the cold summary cannot say where the scene
  is or who is who. Mitigation: add a setup shot or open on the
  establishing visual.
- **Punchline needs outside knowledge.** Signal: the "why is it funny"
  answer cites something not in the cut. Mitigation: supply it visually or
  pick another bit.
- **Too many characters.** Signal: more than ~4 named characters in a
  40–60s cut. Mitigation: the shot plan must introduce each one visually,
  or cut one.
- **Narration-dependent.** Signal: the summary's key plot point comes from
  narration outside the cut. Mitigation: show it or drop the bit.
- **Cold summary paraphrases the episode wiki.** Signal: the summary
  contains facts (names, backstory, episode numbers) that appear nowhere in
  the cut or the plan. Mitigation: rewrite the summary from the transcript
  and plan only, and mark every fact's source.
- **The setup is in the plan but after the joke.** Signal: the establishing
  visual is in shot 3 while the first line lands in shot 1. Mitigation:
  move the setup to the first shot — the viewer must know where they are
  before the joke starts.

## Verification

The cut NOTE contains a cold-summary paragraph plus the four-question
answers, and every outside-knowledge item has a visual supply or a cut
decision recorded next to it. Read it back: the summary is writable from
the cut and plan alone, and no answer cites the episode wiki or the show's
backstory.

What a **bad success** looks like: a cold summary that paraphrases the
episode's wiki page instead of the cut. It passes inspection while proving
nothing about the cut — if the summary is longer or more detailed than the
cut's own transcript supports, the check was not run.

## When to abandon the procedure mid-run

If the bit is a pure in-joke — funny only to people who heard the whole
episode — stop trying to make it clear cold. Either accept it as a fans-only
clip and label it so in the plan (it will reach fewer people, and that is a
known cost), or pick a different bit. Forcing exposition onto a bit that has
none manufactures setup the story does not support.
