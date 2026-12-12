# Skill manifest

Updated 2026-12-11. `manifest.json` records source paths and provenance.

| Group | Skills |
|---|---|
| agents | 12 |
| ai-series | 8 |
| coding | 13 |
| design | 8 |
| games | 14 |
| principles | 21 |
| verification | 6 |
| video | 9 |
| writing | 9 |
| **total** | **100** |

## Skills

| Skill | Group | Files |
|---|---|---|
| `3d-lookdev-loop` | games | 6 |
| `3d-model-pipeline` | games | 6 |
| `3d-terrain-and-shores` | games | 4 |
| `afterhours-save-load` | games | 4 |
| `ai-voiceover-voices` | video | 1 |
| `architect` | coding | 4 |
| `arena` | agents | 1 |
| `automate-me` | agents | 1 |
| `blast-radius` | verification | 1 |
| `bro` | writing | 1 |
| `cartoon-exposition-gate` | ai-series | 1 |
| `cartoon-pacing-gate` | ai-series | 1 |
| `cartoon-shot-motion-gate` | ai-series | 1 |
| `catching-dialogue-video-defects-early` | ai-series | 1 |
| `checking-clip-pacing` | ai-series | 1 |
| `checking-prebuild-drama` | ai-series | 1 |
| `checking-speaker-attribution` | ai-series | 1 |
| `checking-story-clarity` | ai-series | 1 |
| `clean-copy` | design | 1 |
| `create-verification-skill` | verification | 4 |
| `customer-obsession` | design | 1 |
| `demo-video-assembly` | video | 5 |
| `design-taste-quiz` | design | 2 |
| `eye` | agents | 3 |
| `feature-demo-studio` | video | 1 |
| `figure-it-out` | agents | 1 |
| `file-transfer` | agents | 2 |
| `foliage` | games | 5 |
| `fun-loop` | games | 3 |
| `gabe-writing` | writing | 5 |
| `game-trailer-marketing` | games | 1 |
| `game-video-generation` | video | 1 |
| `godot-reupload-defense` | games | 1 |
| `good-css` | coding | 9 |
| `how` | writing | 5 |
| `humanizer` | writing | 6 |
| `in-my-voice` | writing | 3 |
| `interface-design` | design | 4 |
| `interrogate` | verification | 5 |
| `layout-qa` | verification | 3 |
| `maintain-verification-skill` | verification | 1 |
| `make-more-fun` | games | 5 |
| `narration-audit` | video | 3 |
| `narration-pacing-audit` | video | 2 |
| `narration-vocab-audit` | video | 2 |
| `no-comments` | coding | 1 |
| `parnas` | coding | 1 |
| `ponytail` | coding | 1 |
| `ponytail-audit` | coding | 1 |
| `ponytail-debt` | coding | 1 |
| `ponytail-gain` | coding | 1 |
| `ponytail-help` | coding | 1 |
| `ponytail-review` | coding | 1 |
| `posting-indie-games` | games | 1 |
| `poteto-mode` | agents | 45 |
| `principle-boundary-discipline` | principles | 1 |
| `principle-build-the-lever` | principles | 1 |
| `principle-encode-lessons-in-structure` | principles | 1 |
| `principle-exhaust-the-design-space` | principles | 1 |
| `principle-experience-first` | principles | 1 |
| `principle-fix-root-causes` | principles | 1 |
| `principle-foundational-thinking` | principles | 1 |
| `principle-guard-the-context-window` | principles | 1 |
| `principle-laziness-protocol` | principles | 1 |
| `principle-make-operations-idempotent` | principles | 1 |
| `principle-migrate-callers-then-delete-legacy-apis` | principles | 1 |
| `principle-minimize-reader-load` | principles | 1 |
| `principle-model-the-domain` | principles | 1 |
| `principle-never-block-on-the-human` | principles | 1 |
| `principle-outcome-oriented-execution` | principles | 1 |
| `principle-prove-it-works` | principles | 1 |
| `principle-redesign-from-first-principles` | principles | 1 |
| `principle-separate-before-serializing-shared-state` | principles | 1 |
| `principle-sequence-verifiable-units` | principles | 1 |
| `principle-subtract-before-you-add` | principles | 1 |
| `principle-type-system-discipline` | principles | 1 |
| `procedural-3d-surfaces` | games | 4 |
| `realtime-3d-lighting` | games | 5 |
| `realtime-foliage-impostors` | games | 9 |
| `recall` | agents | 1 |
| `reflect` | agents | 5 |
| `sdf-ambient-occlusion` | coding | 13 |
| `setup-pstack` | agents | 1 |
| `show-me-your-work` | agents | 3 |
| `skill-evaluator` | agents | 1 |
| `software-you-can-love` | design | 2 |
| `speaker-style-setup` | video | 3 |
| `steam-page-critique` | games | 1 |
| `suckless` | design | 1 |
| `swarm` | agents | 1 |
| `tdd` | verification | 1 |
| `teach` | writing | 1 |
| `technical-writing` | writing | 1 |
| `typescript-best-practices` | coding | 2 |
| `ui-capture-cdp` | video | 5 |
| `ui-screenshot-review` | design | 4 |
| `unclecore` | design | 1 |
| `unslop` | writing | 1 |
| `value-oriented-programming` | coding | 1 |
| `why` | writing | 13 |

## Added during the move into dotfiles

Preserved `design-taste-quiz`, `fun-loop`, and `ui-screenshot-review` from the
standalone checkout, including its calibrated taste profile. Imported
`clean-copy` from the local Claude installation.

## Imported from boulder (2026-09-06)

A second, independently-built 98-skill checkout was found at
`~/p/skillz-local-98skill-20260906` on boulder.local — unrelated git history,
never pushed anywhere, materialized in one ~34-minute session on 2026-09-06.
It was preserved as-is (not merged) and diffed against this repo by slug.

Of its skills not already covered here, 12 were self-authored, provenance-clear,
had no dependency on anything not imported, and needed no rewrite — imported
verbatim on the `import-boulder-skills` branch: `interface-design`,
`layout-qa`, `eye`, `file-transfer`, `skill-evaluator`, and all 7 `video/*`
skills (a video-narration production pipeline: `feature-demo-studio` is the
orchestrator over `ui-capture-cdp`, `demo-video-assembly`, the three
`narration-*-audit` skills, and `speaker-style-setup`).

Not imported, left in the preserved build pending an owner decision:
- `audit-design`, `audit-google-design`, `audit-sun-design`, `audit-win95-design`,
  `multi-audit` — each audit skill ships its own 500-900 line reproduction of a
  vendor HIG (Apple/Google/Sun/Microsoft) with no licence established for the
  copy; `multi-audit` only orchestrates the other four.
- `benny/setup-benny`, `benny/triage-issue-reports`, `benny/reproduce-and-fix-issues`
  — genuinely pstack-licensed (MIT) per their own SKILL.md, but structured as a
  non-invocable Cursor automation pack (`disable-model-invocation: true`,
  external Slack/tracker config), a different consumption model than every
  other skill here.

Not imported as duplicates of what this repo already carries: the 6-way
`ponytail/*` split (same MIT source as the already-tracked, consolidated
`ponytail-lazy-coding`) and `ai-tells` (same tropes.fyi taxonomy already
embedded as a reference inside `writing/gabe-writing/`). The ponytail split
was imported on 2026-12-01 (see "Ponytail vendored" below), superseding
that call.

Not imported, internal-sourced per the preserved build's own README
("adapted from an internal write-up"): `gdoc-writing-tips`,
`how-to-write-a-skill`. The 24 employer-specific skills were also excluded.

Full delta matrix and counts: see knot `gabeochoa/manager` for this task.

## Ponytail vendored (2026-12-01)

The six upstream ponytail skills (`ponytail`, `ponytail-audit`,
`ponytail-debt`, `ponytail-gain`, `ponytail-help`, `ponytail-review`) are
vendored under `coding/` from `DietrichGebert/ponytail` at pinned commit
`ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10` (v5.3.3, 2026-11-22), fetched
2026-12-01. `ponytail-review`, `ponytail-audit`, and `ponytail-debt` are
byte-identical to the pin. `ponytail`, `ponytail-help`, and `ponytail-gain`
carry small recorded modifications for the hookless skillz install (see
`manifest.json` variants and `THIRD_PARTY_NOTICES.md`).

The condensed `ponytail-lazy-coding` derivative was retired in the same
pass. Upstream v5.3.3 already carries its two local additions, verified in
the pinned text: the codebase-reuse ladder rung ("Already in this
codebase...") and the root-cause bullet ("grep every caller... fix the root
cause once in the shared code"). Its process-rules sentence was carried
into the core skill as a recorded modification. The marketplace
`ponytail@ponytail` plugin was disabled after the skillz install verified,
so only one copy claims the lazy-mode triggers. The standalone `~/p/ponytail`
clone — 294 commits behind origin at v4.7.0 with three local test/doc
commits, all superseded upstream by `scripts/check-versions.js` and the CI
rule-copy step — was retired. Re-pin procedure: `ponytail-help`'s Update
section and `THIRD_PARTY_NOTICES.md`.

## Resolved this pass

| Skill | Resolution |
|---|---|
| `customer-obsession` | moved to `design/customer-obsession`; the updated installed copy superseded the flat repo copy after verifying that its contents matched, and the flat copy was removed only afterwards. `pending_move` cleared. |
| `ponytail-lazy-coding` | retired 2026-12-01; replaced by the six vendored `coding/ponytail*` skills (see "Ponytail vendored" above). |

`in-my-voice` was imported from the agent platform's skill loader and generalized
before it was tracked. Its unsanitized source is kept ignored under `.local/`.

## Pending hosts

| Host | State |
|---|---|
| workstation-b | Offline for every attempt in this pass and the one before it. Not reachable, so no inventory is claimed. This is the only host-side gap left in the repo. |

Conflict and deferral detail is in `CONFLICTS.md`.
