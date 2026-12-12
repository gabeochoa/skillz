# ai-series — pre-assembly video gates

Origin: Dec 11, 2026. Gabe's viewer review of Cold Transmission S1E1 v2
caught four regressions **after** a full build was assembled — voices over
still mouths, a voice belonging to the wrong person on screen, shots that
run too slowly or too long, and a plot a fresh viewer cannot follow. He
asked for skills that catch all of it **earlier**. This set is the answer:
one shared parent skill plus one instrument set per production line. Every
check runs **before** the full build is assembled, not after.

## The three shared checks

1. **Speaker / mouth attribution** — the voice owner is the on-camera
   person whose mouth moves. Radio lines show the radio; narration means
   still mouths.
2. **Pacing** — shot lengths fitted to their lines; a visual beat every
   few seconds; the hook inside the first three seconds; no dead air.
3. **Exposition / plot clarity** — a fresh viewer can state the premise,
   the characters, and what is at stake, from the cut alone, with no
   outside knowledge.

## The set

| Skill | Line | What it is |
|---|---|---|
| `catching-dialogue-video-defects-early` | Shared parent | The three checks, line-agnostic, at four pipeline slots: shot-list lock, first-clip test, rough-cut gate, assembly gate. Start here. |
| `checking-prebuild-drama` | Maya & Daniel / The Block | One skill, Checks A/B/C with the M&D numbers: mouth-band MAD 2x the per-take still-window floor, F0 cross-check, fitted time words / 2.5 + 0.5s, four-question cold read. Slots into the shot checklist as §16/17/18. |
| `cartoon-shot-motion-gate` | Lady & Friends | Per-shot MOVING/FROZEN verdict before the splice. Decisive instrument: same-second cross-version diff-maps + tight-box phase correlation. The ≥3 MAD threshold is a supporting check only — it does not reject known-bad v14 S13. |
| `cartoon-pacing-gate` | Lady & Friends | Shot-length table on the assembly spec before the build. Bar ~3s/cut; TRIM past 5s mean/median; FAIL past 6.5s/7s with frozen holds. |
| `cartoon-exposition-gate` | Lady & Friends | Cold-viewer story legibility, twice: at the storyboard (fresh viewer reads the panels, compare to the bible's thread ledgers) and on the assembled episode. An unshown object transfer is a FAIL, not a nit. |
| `checking-speaker-attribution` | Come Town / Podcast Pencil | Speaker map at cut verification; gates keyframe generation. Handles the hard cases: overlapping speech, one voice voicing two characters, low-confidence attributions. |
| `checking-clip-pacing` | Come Town / Podcast Pencil | Pacing table at cut verification; gates keyframe generation. Slowdown cap 1.15x, a beat every ~3s, hook in the first 3s, no dead air over ~1.5s without an assigned beat. |
| `checking-story-clarity` | Come Town / Podcast Pencil | Cold summary at cut verification; gates keyframe generation. Every outside-knowledge item is supplied visually or cut from the plan. |

## How the lines map to the shared checks

| Shared check | Cold Transmission | Maya & Daniel | Lady & Friends | Come Town |
|---|---|---|---|---|
| Speaker / mouth | Parent skill, applied to the v3 rebuild | `checking-prebuild-drama` Check A | Does not apply (silent by design) — the motion gate is the analogue | `checking-speaker-attribution` |
| Pacing | Parent skill, applied to the v3 rebuild | `checking-prebuild-drama` Check B | `cartoon-pacing-gate` (spec) + `cartoon-shot-motion-gate` (shot) | `checking-clip-pacing` |
| Exposition / plot clarity | Parent skill, applied to the v3 rebuild | `checking-prebuild-drama` Check C | `cartoon-exposition-gate` | `checking-story-clarity` |

Cold Transmission has no line-specific skill yet — it applies the parent
skill directly. If its checks grow line-specific numbers (voice locks,
fitted times, known-bads), they become a `checking-prebuild-ct` skill here.

## Rules every skill in this set follows

- Per `gating`: every check owes an anchor outside the pipeline, a
  known-bad it demonstrably rejects, and a written statement of what it
  cannot catch. No numeric threshold without a measured noise floor.
- The checks run before assembly. A post-assembly review is a different
  skill's job; these gates feed it, they are not the verdict.
- A gate that passes its known-bad is not a gate. The Dec 11 known-bads
  are the set's regression tests: CT S1E1 v2 (all four regressions),
  Ep2 v14 / Ep3 v19 frozen footage, S1E10 unit 2's line over an empty
  room, Tall Man v1's crosstalk and slowdown, Sedaris's quoted Snowball
  line, Zero S1's narration-dependent setup.

## Adopting this set for a new line

1. Read the parent skill `catching-dialogue-video-defects-early`.
2. Write the line's instruments with its own numbers, anchors, and
   known-bads — one skill per check, or one skill with the three checks,
   whichever the line's pipeline reads better.
3. Name where each check slots into the line's pipeline (before assembly,
   not after) and what it gates.
4. Add the skill(s) to this folder, symlink them into the installed
   skills directory, and register them in `manifest.json`, `MANIFEST.md`,
   and the skillz `README.md` count — then run
   `bin/check_manifest_sync.py` and confirm it passes.
