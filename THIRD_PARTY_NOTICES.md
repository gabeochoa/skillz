# Third-party notices

Most of the collection is vendored rather than authored here. This file records where
each piece came from, which files it covers, and what is known about its licence.

Nothing below is a guess. Every licence claim names the artifact it was read
from. Where something could not be established, it says so, and `PUSH_BLOCKED.md`
says what is left to decide.

## Summary

| Origin | Files covered | Licence | Proven from |
|---|---|---|---|
| pstack (`cursor/plugins`) | 44 skills | MIT, © 2026 Lauren Tan | `pstack/LICENSE` at a pinned commit, read from a local clone and re-read from the GitHub API |
| good-css (`vojtaholik/good-css`) | `coding/good-css/` | MIT, © 2026 Vojta Holik | the good-css.com site footer, read 2026-10-07; the repo LICENSE file itself was not read (GitHub unreachable from the import hosts) |
| humanizer (`blader/humanizer`) | `writing/humanizer/` | MIT, © 2025 Siqi Chen | `LICENSE` file inside the imported skill package (v4.0.0), read 2026-11-25 |
| ponytail | `coding/ponytail*/` (6 skills) | MIT, © 2026 DietrichGebert | upstream `LICENSE` at pinned commit `ebd8654`, byte-identical to the vendored text |
| tropes.fyi taxonomy | part of `writing/gabe-writing/references/ai-tells.md` | no terms published | the public site, checked this pass |
| repo owner | `writing/gabe-writing/`, `writing/in-my-voice/`, `design/customer-obsession/`, `coding/value-oriented-programming/`, `design/interface-design/`, `verification/layout-qa/`, `games/godot-reupload-defense/`, `games/steam-page-critique/`, `games/foliage/`, `coding/sdf-ambient-occlusion/`, `coding/parnas/`, `games/make-more-fun/`, `agents/eye/`, `agents/file-transfer/`, `agents/skill-evaluator/`, `games/3d-lookdev-loop/`, `games/realtime-3d-lighting/`, `games/procedural-3d-surfaces/`, `games/3d-model-pipeline/`, `games/3d-terrain-and-shores/`, `games/realtime-foliage-impostors/`, `video/*` (7 skills), all of `bin/`, and the repo's own docs | the owner's own work | authorship |

The collection contains 89 skills: 44 pstack skills, six ponytail skills
(three verbatim at the pinned commit, three with recorded local
modifications), one good-css-derived skill, one verbatim MIT-vendored skill
(humanizer), 36 other authored or derived skills, and one local import. `manifest.json` carries the same facts per skill
under `provenance`, and is the machine-readable version of this file.

## Afterhours save/load

`games/afterhours-save-load/` contains original instructions authored
for this collection. The design was informed by the user-provided September 2026
discussion of save/load reliability by James Tusha and others, and inspection of
the owner's Afterhours engine. No discussion text or engine source is reproduced.

## Parnas

`coding/parnas/` contains original instructions authored for this
collection. It distils D. L. Parnas, "On the Criteria To Be Used in
Decomposing Systems into Modules", Communications of the ACM 15(12),
December 1972. Ideas are paraphrased and credited; no text of the paper is
reproduced beyond short phrases and the KWIC example's shape.

## Suckless and Software You Can Love

`design/suckless/` and `design/software-you-can-love/`
contain original instructions authored for this collection. They paraphrase
ideas from the suckless.org philosophy page, softwareyoucan.love, Loris Cro's
essays "Playing the Open Source Game" and "My Software North Star", and five
Software You Can Love 2022 talks by Mindy Preston, Jeff Fowler, Stevie Hryciw,
Stephen Gutekanst and Karsten Schmidt. No source text or transcript is
reproduced beyond short phrases; credit goes to the original authors.

## pstack

Covers the 44 skills whose `manifest.json` entry records
`"upstream_repo": "https://github.com/cursor/plugins"`. List them with:

```bash
jq -r '.skills[] | select(.provenance.upstream_repo // "" | contains("cursor/plugins")) | .slug' manifest.json
```

| Fact | Value |
|---|---|
| Upstream repository | `https://github.com/cursor/plugins` (public) |
| Path within it | `pstack/skills/<slug>` |
| Pinned commit | `46125561306434d8a1d7745d540d8932ab0cd2a2`, dated 2026-08-21T03:10:04Z |
| Plugin version at that commit | `0.14.2`, from `pstack/.cursor-plugin/plugin.json` |
| Licence | MIT |
| Copyright | (c) 2026 Lauren Tan |
| Full text | `licenses/pstack-MIT.txt` |

How it was established, after an earlier pass recorded it as unprovable:

1. A shell-history line recorded a clone of `cursor/plugins`, followed by a `cd`
   into `plugins/pstack`. That clone is still on the machine, clean, at commit
   `4612556`.
2. `pstack/LICENSE` was read from it directly: MIT, © 2026 Lauren Tan.
3. `cursor/plugins` was confirmed to be a public repository, and the same
   `LICENSE` blob was re-read from the GitHub contents API pinned to that exact
   commit. Both reads agree, 1067 bytes, blob
   `6b5400237fdf6545be0b8fae370d6f2fcff8fb25`.
4. `pstack/.cursor-plugin/plugin.json` at the same commit independently declares
   `"license": "MIT"`.
5. `licenses/pstack-MIT.txt` is a verbatim copy, diffed byte-identical against
   both the clone and the API read.

MIT requires the copyright notice and permission notice to travel with copies and
substantial portions, which `licenses/pstack-MIT.txt` does.

**Which copies are verbatim.** 42 of the 44 are byte-identical to the pinned
commit, verified against the source files. Two are modified here:

| Skill | Change |
|---|---|
| `automate-me` | one bullet in the preferences list, disambiguated |
| `poteto-mode` | the principle-group heading in `SKILL.md`, and one line in `playbooks/eval.md` |

Both changes exist because a bare capitalized word meaning "meta-level" was
indistinguishable from an employer name to the publishability scanner. MIT
permits modified copies. Each skill's `manifest.json` entry records
`matches_upstream_at_pinned_commit` so the two are never mistaken for verbatim.

## ponytail

Covers the six skills under `coding/ponytail*/` (`ponytail`,
`ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`,
`ponytail-review`), vendored 2026-12-01. List them with:

```bash
jq -r '.skills[] | select(.provenance.upstream_repo // "" | contains("DietrichGebert/ponytail")) | .slug' manifest.json
```

| Fact | Value |
|---|---|
| Upstream repository | `https://github.com/DietrichGebert/ponytail` (public) |
| Path within it | `skills/<slug>` |
| Pinned commit | `ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10`, dated 2026-11-22T02:31:58Z |
| Plugin version at that commit | `5.3.3`, from `.claude-plugin/plugin.json` |
| Licence | MIT |
| Copyright | (c) 2026 DietrichGebert |
| Full text | `licenses/ponytail-MIT.txt` |

How the licence was established:

1. The upstream clone was fetched on 2026-12-01 and `LICENSE` was read
   directly at the pinned commit `ebd8654`. It diffs byte-identical against
   `licenses/ponytail-MIT.txt`.
2. `.claude-plugin/plugin.json` (version `5.3.3`) and `package.json` at the
   same commit both declare `"license": "MIT"`.
3. The same `LICENSE` text was previously read from two independent copies:
   the local v4.7.0 clone at `45f7d2f83fb430a65fd512a98ad7b14d79e06636` and
   the marketplace v4.8.4 cache at `16f29800fd2681bdf24f3eb4ccffe38be3baec6b`.

MIT requires the copyright notice and permission notice to travel with
copies and substantial portions, which `licenses/ponytail-MIT.txt` does.
The core skill also carries `license: MIT` in its frontmatter; the five
satellite skills carry no licence field upstream.

**Which copies are verbatim.** Three of the six are byte-identical to the
pinned commit, verified by diff against `git archive` output at the pin:
`ponytail-review`, `ponytail-audit`, and `ponytail-debt`. Three are
modified here, because this collection installs skills without the plugin
hooks the upstream text assumes:

| Skill | Change |
|---|---|
| `ponytail` | activation line reworded for a hookless install (stays active once loaded; no auto-activation or persisted level), and the never-cut paragraph gains a sentence keeping project process rules outside laziness |
| `ponytail-help` | plugin-only sections replaced: Codex invocation names the skill for the index, the Band section is removed, Configure Default Mode drops the hook env-var/config settings, Update describes the skillz re-pin procedure, and level persistence is session-only |
| `ponytail-gain` | benchmark source line points at the upstream repo URL instead of a `benchmarks/` path that is not vendored here |

MIT permits modified copies. Each skill's `manifest.json` entry records
`matches_upstream_at_pinned_commit` and, for the three modified skills, the
`modification` and its reason, so none is mistaken for verbatim. The
`variants` list records the same three differences.

**The retired derivative.** Until 2026-12-01 this collection instead
carried `coding/ponytail-lazy-coding`, a condensed derivative of the
upstream ruleset. It was retired in the vendoring pass. Its two local
additions needed no fold-in edit: upstream v5.3.3 already carries the
codebase-reuse ladder rung ("Already in this codebase (a helper, component,
service, pattern)?") and the root-cause bullet ("grep every caller of the
function you touch, then fix the root cause once in the shared code"),
verified in the pinned `skills/ponytail/SKILL.md`. Its process-rules
sentence was carried into the core skill as the recorded modification
above, and its review mode is now the separate `ponytail-review` skill.

**Plugin and clone retirement.** The marketplace `ponytail@ponytail` plugin
was disabled after the skillz install verified, so one copy claims the
lazy-mode triggers. The standalone `~/p/ponytail` clone (v4.7.0, 294
commits behind origin) was retired in the same pass. Its three local
commits — a version-parity test, running the rule-copy drift check under
`npm test`, and CORRECT process docs — are superseded upstream:
`scripts/check-versions.js` guards version drift across seven files and
`.github/workflows/test.yml` runs `scripts/check-rule-copies.js` as a CI
step, both verified at the pinned commit, so no patches were preserved.

**Re-pinning.** Fetch the upstream repo, copy each `skills/<slug>/SKILL.md`
over `coding/<slug>/`, re-apply the three recorded modifications, update
the pinned commit, version, and `matches_upstream_at_pinned_commit` flags
in `manifest.json`, refresh this section, then run
`bin/check_manifest_sync.py`, `bin/public_check.py`, and `bin/install.sh`.
`skills/plugin.json` upstream is a host manifest for skills-directory
installs and is not vendored; the skillz layout has no place for it.

## tropes.fyi

`writing/gabe-writing/references/ai-tells.md` uses the public tropes.fyi
taxonomy of AI writing tells, restated rather than copied.

Checked this pass: the site publishes no terms. `/terms`, `/about`, and
`/license` all return 404, and the served page carries no licence statement. So
the taxonomy is attributed-but-unlicensed, and the mitigation is the one already
in place: the reference keeps the restatement, never the original wording. That
is why this is not a blocker.

## in-my-voice

`writing/in-my-voice/` is the owner's own text. It was written after
reading a same-named skill served by an agent platform's skill loader, whose
source lives in the employer's monorepo and is therefore proprietary and
unpublishable. The unsanitized loader body is kept out of the tracked tree, under
`.local/`.

Measured against that retained source this pass:

| Measure | Result |
|---|---|
| Sentences shared verbatim | 0, across `SKILL.md` and both reference files |
| Longest shared run in `SKILL.md` | 66 characters, the list of literal routing keywords a user types |
| Other shared runs | the slash-command name and its argument line, and one config file path |
| Share of tracked bytes in runs of 40+ characters | 2.8% of `SKILL.md`, 0% of `post-types.md`, 1.4% of `profile-fields.md` |

Two example lines and one sentence that still echoed the source were reworded in
this pass, which removed every remaining prose run. What is left is functional:
a command name, its arguments, the words a user types to trigger a route, and a
path. The prose is the owner's.

What is not eliminated is the idea and the shape: compile a voice profile from
past writing, then draft to it, with post types and a change-summary workflow.
That is a residual judgment call for the owner, recorded in `PUSH_BLOCKED.md`,
not an unproven fact.

## value-oriented-programming

`coding/value-oriented-programming/SKILL.md` is the owner's own
distillation of two public C++Now talks by Tony Van Eerd, "You Say You Want to
Write a Function" (Part 1, 2023) and "Return of the Values" (Part V, 2024). The
talks are attributed in the skill body. It is not part of pstack or any other
bundled pack.

The installed copy on the owner's machine also carries `excerpts-part1.md` and
`excerpts-part5.md`: roughly 28KB of verbatim auto-generated caption transcript
from those two talks. That is substantial verbatim third-party content with no
licence granting redistribution, so it is not tracked. It lives in the untracked
local overlay instead, and `OVERLAY.md` records what it is and how to re-obtain
it. `SKILL.md` does not reference those files and is complete without them.

## ui-screenshot-review and design-taste-quiz

Both were written here on 2026-09-06. No upstream file was copied, and no upstream
text is reproduced — every fetch of the sources below returned a summary rather
than the document, so there was nothing to copy even had that been the intent.
What crossed over is factual and conventional: threshold numbers that are either
published standards or widely repeated craft rules, and structural ideas about
how a review skill should be organised. Recorded anyway, because "we read these
first" is worth stating.

| Source | What it contributed |
|---|---|
| [`anthropics/claude-code`](https://github.com/anthropics/claude-code/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md) `frontend-design` | the anti-slop framing: naming specific defaults that read as AI output, and concentrating boldness in one element |
| [`gregorymm/design-review-plugin`](https://github.com/gregorymm/design-review-plugin) (MIT per its repo listing) | numeric thresholds — spacing scale, 16px body minimum, 130–150% line height, three text styles, standard icon box sizes, "identical or clearly different" |
| [`rknall/claude-skills`](https://github.com/rknall/claude-skills/tree/main/ui-design-review) `ui-design-review` | WCAG structure, and the finding shape: criterion, severity, impact, remediation |
| [`Dammyjay93/interface-design`](https://github.com/Dammyjay93/interface-design) | the split between reviewing and de-slopping |

The WCAG ratios, Nielsen's heuristics, and the typographic measure guidance are
public standards and long-established craft, not any of these authors' property.

The game-UI half comes from the owner's own
`~/p/wm_afterhours/prompts/design_rules.md`, outside this repo. That file also
sits beside six vendored platform HIGs (Apple, Google, Atlassian, USWDS,
Microsoft Win95, Sun Java) which are **not** vendored into this repo — the skill
only points at their paths on the owner's machine.

Licences for `rknall/claude-skills` and `Dammyjay93/interface-design` were not
established. That is not currently a distribution question, since neither is
copied; it would become one if any of their text were ever imported.

## dream-loop

`games/fun-loop/` was written here on 2026-09-08 after reading
[`achimala/dream-loop`](https://github.com/achimala/dream-loop) (MIT, © 2026 Anshu
Chimala). No text is copied. An earlier draft carried three clauses close enough to
the original to need the licence notice; they were rewritten, so nothing here is a
text derivation and no notice obligation attaches. Credit is recorded anyway, because
the shape of the skill is plainly owed to it.

What the structure owes to it:

- the gated tier ladder, and the rule that a tier's cap holds until every gate below
  it passes
- a fresh-context subagent judge, given the artifact plus the previous round's
  artifact and verdict
- the LANDED / PARTIAL / NOT DONE pass over the previous round's directives
- the output shape: score, tier, blocking items first, then a bounded list of further
  directives, each naming an element and a magnitude
- the wall-clock budget, the self-check before submitting to the judge, and the
  mandated structural change when the score stalls

What is original here: the target (whether a design doc's own fun claim survives a
build, rather than whether a render matches concept art), the bot-playtest harness and
its metrics, and the computed-cap mechanism — gates are computed from those metrics
before the judge is invoked, and the judge scores only within the cap. dream-loop lets
its judge assess its own gates, which is sound when the judge can see a screenshot and
unsound for an unattended judge scoring something as soft as fun.

## clean-copy

Imported verbatim from `~/.claude/skills/clean-copy` on 2026-09-19.
The local copy contains no upstream attribution or licence declaration.
This record does not grant redistribution rights.

## The owner's own work

Authored here and covered by whatever licence the repo itself adopts:

- `writing/gabe-writing/`, built on the tropes.fyi taxonomy noted above
- `writing/in-my-voice/`
- `design/customer-obsession/`
- `design/design-taste-quiz/`, `design/ui-screenshot-review/`,
  and `games/fun-loop/`
- `coding/value-oriented-programming/`
- `bin/` in full, including `public_check.py`, `install.sh`, and the tests
- `README.md`, `CONTRIBUTING.md`, `MANIFEST.md`, `INVENTORY.md`, `CONFLICTS.md`,
  `OVERLAY.md`, `LICENSE_DECISION.md`, this file, and `PUSH_BLOCKED.md`

This repo carries no `LICENSE` file. Until the owner chooses one, that work is
all rights reserved by default. See `LICENSE_DECISION.md`.

## good-css

`coding/good-css/` restructures the content of https://good-css.com
(source repo github.com/vojtaholik/good-css) into one `SKILL.md` index plus one
reference file per category. Entry text, code samples and the per-entry credits
are copied from the site; the workflow and "lessons from applying it" sections
in `SKILL.md` are written here. The site footer states "MIT License" and
"© 2026 Vojta Holik". The upstream `LICENSE` file has not been read: the
import hosts could not reach GitHub. Read it before any public push and record
it here.

## Humanizer

`writing/humanizer/` is the upstream skill package from
`github.com/blader/humanizer` (MIT, (c) 2025 Siqi Chen), imported as
published (SKILL.md frontmatter records version 4.0.0 and `license: MIT`).
The upstream `LICENSE` file travels inside the skill directory. The copy was
taken from a loose staging folder on juniper on 2026-11-25 and was not
diffed byte-for-byte against upstream.

## SDF ambient occlusion

`coding/sdf-ambient-occlusion/SKILL.md` (the guidance text) was
authored for this collection, distilled from Yusef28's public video
*9 Ways to Make Ambient Occlusion* (youtube.com/watch?v=OZdgFDEg-Zs).
`references/ao-collection.glsl` transcribes short AO routines shown in that
video, originally published in Shadertoys by their respective authors
(Shane, Inigo Quilez (iq), XT95, and others named in `references/frames/`);
Shadertoy licensing varies by shader and was not individually verified.
`references/frames/*.jpg` are screenshots from the video, kept as the
transcription sources.

## Make more fun

`games/make-more-fun/` (the guidance text) was authored for
this collection, distilled from Hirokazu Yasuhara's public talk
*How to make a game "fun"* (Digital Dragons;
youtube.com/watch?v=J-3avMBqJ9s), hosted by Brandon Sheffield.
`references/transcript.md` reproduces YouTube's automatic captions
verbatim, errors included, as the checking source;
`references/yasuhara-method.md` records the corrected names (Caillois,
Huizinga, limbic system) and flags every caption reading it could not
settle. No other talk text is reproduced.

## Foliage

`games/foliage/` (the guidance text) was authored
for this collection, distilled from Jobye Karmaker's public talk
*Approaching Modular Vegetation in Games* (Digital Dragons;
youtube.com/watch?v=NuBMKTFLBFE), on building Middle-earth: Shadow of
War's vegetation solo. `references/transcript.md` reproduces YouTube's
automatic captions verbatim, errors included, as the checking source;
`references/karmaker-method.md` records the corrected names
(SpeedTree, Monolith, Respawn) and flags every caption reading it
could not settle. No slides, demos, or links from the talk are
reproduced.

## Real-time 3D game skills

`games/3d-lookdev-loop/`, `games/realtime-3d-lighting/`,
`games/procedural-3d-surfaces/`, `games/3d-model-pipeline/`,
`games/3d-terrain-and-shores/`, and
`games/realtime-foliage-impostors/` contain original instructions,
scripts, and reference data authored for this collection. They adapt
general outdoor-scene lookdev practice (phased build order, blind
review, lighting calibration, texture analysis, terrain and vegetation
checks) from offline rendering to real-time Raylib/Afterhours/glTF
games. The guidance text, all Python checkers, the test suites, and
the species reference data in
`games/realtime-foliage-impostors/data/species_ref.json` were written
from general 3D graphics, lighting, botany, and QA principles. No
third-party text, code, data tables, or assets are reproduced.
