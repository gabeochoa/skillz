---
name: cartoon-exposition-gate
description: >-
  Cold-viewer story-legibility gate for the Lady & Friends cartoon
  pipeline: can a fresh viewer say what's going on without having seen
  earlier episodes? Runs at the storyboard stage (before any animation)
  and again on the assembled episode. Use when a storyboard is boarded;
  when an episode is assembled; and when a review flags a plot or
  continuity confusion. Triggers on "plot isn't obvious", "exposition",
  "fresh viewer", "follow the story", "cold watch".
metadata:
  version: 1.0.0
---

# cartoon-exposition-gate

The cartoon's version of "the plot isn't obvious, not enough exposition, a
fresh viewer can't say what's going on." Gabe caught it on Cold Transmission
S1E1 v2 after a full build was assembled. In the cartoon the same failure
is a story that only makes sense if you already know it: a cherry that
teleports from jar to paw to ribbon across two cuts with the crossing
unshown, a dough-bin plant that is never shown in the shot where the story
needs it, a door whose state contradicts the last time you saw it. The
continuity bible already carries thread ledgers for these — but there is no
formal check that a viewer who has never seen the episode can follow them.
This gate is that check, run BEFORE animation (at the storyboard) and again
on the assembled episode.

## The bar

**A fresh viewer watches the shots in order, with no context, and writes
down what happened. What they write must match the intended story beats.**
Not the dialogue (there is none — the cartoon is silent by design), not the
jokes, not the tone: the *events*. Who wanted what, what moved where, what
changed. If the viewer cannot say what happened, the episode fails
exposition — no matter how on-model the frames are.

## When NOT to use this skill

| Situation | Use |
|---|---|
| Checking whether a single frame is on-model | The per-shot review (cast locks, size locks) — exposition is about the sequence, not the frame |
| Checking whether the motion is real | `cartoon-shot-motion-gate` — a shot can move and still not advance the story |
| Checking whether the shots are the right length | `cartoon-pacing-gate` — a well-paced episode can still be illegible |

## Method

### 1. The cold watch (storyboard stage)

A fresh viewer — a subagent with NO context (no bible, no shots.json, no
prior episodes, no build notes) — reads the storyboard panels in order
(`episodes/storyboard-vertical/panel-EP<N>-S<NN>-*.webp`) and writes down,
shot by shot, what happened. One or two sentences per shot. No prompting
toward the intended story.

### 2. Compare to the intended beats

The intended beats come from `episodes/EP<N>-shots.json` + the continuity
bible's thread ledgers (`mock-episode/continuity/CONTINUITY-BIBLE.md`):
the croissant thread, the cherry thread, the door ledger, the tower/sack
ledger. For each shot, ask:

- **Does the viewer's account match the intended beat?** If they say
  "the cat looks at a jar" where the beat is "Niblet wants the cherry in
  the sealed jar," the shot is legible. If they say "I don't know what
  he's looking at," it is not.
- **Does every object transfer have a visible crossing?** The cherry must
  be seen moving jar → paw → ribbon, not teleporting across a cut. The
  lid must be seen tipping off the shelf and landing on the cake. The door
  must be seen opening or closing, or its state must match the last time
  it was shown. An unshown crossing is an exposition fail, not a nit.
  (Recorded nits that are exactly this class: the cherry's jar→paw and
  paw→ribbon ellipses at the 25.5/33.5 joints; the S01 dough-bin plant
  unshown; the S11 cherry travel grazing the cake face mid-travel.)
- **Does every character's want read on screen?** Niblet wants the cherry
  (heart-eyes, gazing up at the sealed jar). Lady guards the door. Fifi
  pipes. If the want is only in the shots.json description and not visible
  in the panel, the shot fails exposition.

### 3. The cold watch (assembled-episode stage)

The same fresh viewer watches the assembled episode (the built file, not
the panels) and writes down what happened, shot by shot. Compare to the
intended beats again. This catches what the storyboard check cannot: a
story that reads on stills but not in motion (a beat that happens too fast
to register, a transfer hidden by a cut, a pose that reads differently in
motion than in the panel).

### 4. Verdict

- **PASS** — the viewer's account matches the intended beats on every
  shot, every object transfer has a visible crossing, every character's
  want reads on screen. The episode is followable cold.
- **FAIL** — any shot where the viewer cannot say what happened, any
  object that teleports across a cut, any want that does not read. The
  fix is at the storyboard (re-stage the shot so the crossing is shown)
  or at the edit (hold the shot longer, add a beat that shows the
  transfer) — NOT at the render. A re-render of the same staging does not
  fix an unshown crossing.
- **CARRIED NIT** — a transfer that is unshown but accepted (the cherry
  ellipses at 25.5/33.5, the dough-bin plant). Recorded, named, and
  carried — not silently passed. A nit becomes a fail when a second
  unshown transfer lands in the same episode, because two teleports in one
  episode is a plot hole, not a nit.

## The three obligations (per `gating`)

**1. Anchor outside the pipeline.** The continuity bible's thread ledgers
+ `EP<N>-shots.json`'s intended beats — written before the storyboard,
  not derived from it. And the fresh viewer themselves: a subagent with no
  context is the one input the pipeline did not choose.

**2. Known-bad it demonstrably rejects.**
- The cherry jar→paw / paw→ribbon ellipses at the 25.5/33.5 joints: the
  viewer cannot say how the cherry got from the jar to the paw, or from
  the paw to the ribbon — the crossing is unshown. The gate reads FAIL
  on those joints (carried as nits in v19/v20 only because they are single
  instances, not a pattern).
- The S01 dough-bin plant unshown: the viewer cannot say where the bin
  came from when it first appears in S10. The gate reads FAIL on S01.
- A version where two unshown transfers land in the same episode: the
  gate reads FAIL on the episode, because two teleports is a plot hole.

**3. What it cannot catch.** Whether the story is *good* — only whether
it is *followable*. A legible episode can still be boring (that is the
pacing gate's and the reviewer's job). It cannot catch a viewer who is
contaminated (has seen the series, read the bible, or been prompted toward
the intended story) — the fresh viewer must genuinely have no context, and
the person running the gate must not brief them. It cannot catch a beat
that reads on stills but not in motion — which is why the gate runs twice
(storyboard AND assembled episode).

## Where it slots into the pipeline

**Twice: at the storyboard stage (before any animation) and on the
assembled episode (before posting).**

- **Storyboard stage:** the cold watch runs on the panels. A shot that
  fails exposition is re-staged BEFORE any animation is spent on it — the
  fix is a staging change (show the crossing, hold the beat, make the want
  visible), not a re-render. This is the check that would have caught
  "the plot isn't obvious" before a single frame was animated.
- **Assembled-episode stage:** the cold watch runs on the built file as
  part of the fresh independent review. The reviewer watches cold and
  writes down the story; if they cannot say what happened, the episode
  fails exposition and does not post — no matter how on-model the frames
  are or how clean the motion gate reads.

## Anti-patterns

| Anti-pattern | Why it survives review |
|---|---|
| **A viewer who already knows the story** | Contamination. A reviewer who has read the bible fills in the gaps themselves and reports the episode legible. The fresh viewer must have NO context — no bible, no shots.json, no prior episodes. |
| **Briefing the viewer toward the intended story** | "Watch for how the cherry gets to the cake" tells them what to look for. The viewer writes down what happened, unprompted, and the comparison happens after. |
| **Treating an unshown crossing as a nit by default** | One unshown transfer is a carried nit; two in one episode is a plot hole. The gate must count them, not wave each one through individually. |
| **Fixing exposition with a re-render** | A re-render of the same staging does not show the crossing. The fix is staging (show the transfer) or editing (hold the beat) — the render is the wrong layer. |
| **Checking exposition on stills only** | A beat can read on a panel and vanish in motion (too fast, hidden by a cut). The gate runs on the assembled episode too, or the motion-stage failure is never caught. |

## References

- `gating` — every gate owes an anchor, a known-bad, and a can't-catch.
- `challenging` — adversarial review; the cold watch is the exposition
  arm of it (a fresh viewer is the skeptic who has not read your bible).
- `cartoon-shot-motion-gate`, `cartoon-pacing-gate` — the sibling gates;
  run together (motion on the shot, pacing on the spec, exposition on the
  sequence).
- `mock-episode/continuity/CONTINUITY-BIBLE.md` — the thread ledgers
  (croissant, cherry, door, tower/sacks) that are the anchor.
- REVIEW-v19.md (§7), REVIEW-v20.md (§7) — the carried nits that are
  exactly the unshown-crossing class (cherry ellipses, dough-bin plant,
  cherry graze).
