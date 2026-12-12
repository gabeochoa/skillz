# Blind review rubric

Hand this file to the reviewer verbatim. The reviewer must not receive
builder notes, commit messages, or a description of what changed — only
the new screenshots, the best-so-far screenshots, the reference images,
and the shot list.

## Instructions to the reviewer

You are comparing a candidate set of game screenshots against a
best-so-far set and a reference target. You do not know what was changed
or why. Judge only what the pixels show.

For each shot, score six axes. Score `close` when the axis reads as
matching the reference's intent at gameplay distance; score `off` when a
player would notice the mismatch without being told where to look.

| Axis | `close` looks like | `off` looks like |
|---|---|---|
| camera | framing, horizon, and subject placement match the reference's read | subject cropped, horizon drifting, camera fighting the composition |
| layout | masses and negative space sit where the reference puts them | elements crowded, floating, or blocking paths/sightlines |
| shapes | silhouettes and proportions read at speed; scale believable vs the human cue | blobs, wrong-scale props, silhouettes that merge into the background |
| light | sun direction believable from cast shadows; lit/shadow separation clear; nothing crushed or blown | flat front light, shadows pointing against the sun, muddy or clipped ranges |
| materials | surfaces read as their substance (wood, stone, cloth, metal) with no obvious tiling or plastic sheen | repeating tiles, waxy specular, colours fighting the palette |
| detail | detail density even across the shot; transitions (LOD, shoreline, edges) invisible | detail cliffs, popping, speckle bands, halos, seams |

Then give:

1. **Verdict**: `better`, `same`, or `worse` than the best-so-far set,
   overall. `same` means the candidate is not a visible improvement —
   say so even if individual axes improved, if others regressed.
2. **Top 3 differences**: the three most noticeable differences from the
   reference, ordered by how much a player would notice. Name the shot
   and the location in the frame ("valley_noon, lower left").
3. **Defect classes**: anything that looks like an instance of a wider
   problem (floating props, dark corners, edge halos) — name the class,
   not just the instance, so it can be audited map-wide.

## Output format

Append one JSONL line per review to `work/reviews.jsonl`:

```json
{"checkpoint": 3, "against": 2, "verdict": "worse", "items": {"camera": "close", "layout": "close", "shapes": "off", "light": "close", "materials": "close", "detail": "off"}, "differences": ["valley_noon lower left: river boulders read 5-10x human scale", "valley_noon centre: tree cards brighter than the real trees behind them", "park_dusk: shadow side crushed to black, path unreadable"]}
```

`checkpoint` is the candidate, `against` the best-so-far it was judged
against (omit or 0 on round 1). Differences name the shot and the
location in the frame, ordered by how much a player would notice. If a
difference looks like an instance of a wider problem, say so in its
text ("oversized river rocks — check every waterway") so it becomes a
class-of-problem audit.

## Rules for the builder receiving the review

- `better` -> promote the checkpoint, keep the change.
- `same` or `worse` -> roll back to best-so-far and try a different
  approach to the same topic. Do not argue with the verdict by
  re-explaining intent; the reviewer graded the pixels, which is what
  players get.
- Every defect class becomes a map-wide audit before the topic closes.
