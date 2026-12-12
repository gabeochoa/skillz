---
name: game-video-generation
description: >
  Generate short-form gameplay marketing videos (Reels/TikTok/Shorts) end to
  end: script a clip, stage it as a deterministic in-engine take (scripted
  e2e run or autoplay recorder), record 60 fps video with real game audio,
  cut a 9:16 big-crop vertical with burned-in hooks and an end-card logo,
  QA with storyboards, and ship one latest cut per clip ID. Use when asked
  to make/record/cut a game clip, reel, TikTok, Short, GIF, or demo video
  from gameplay, to re-record or fix a clip from feedback, or to set up an
  automatic script -> record -> cut pipeline. Pairs with posting-indie-games
  (what to post) and ai-voiceover-voices (the voice track).
node: cli
---

# Game Video Generation

Turn gameplay into short-form clips with a repeatable pipeline:

```
script -> staged take (e2e / autoplay) -> record (60 fps + real audio)
       -> spec JSON -> cut 9:16 + hooks + logo -> storyboard QA -> ship
```

The take is staged in-engine, never hand-played into a screen recorder.
A scripted take is repeatable, frame-accurate, and re-recordable after
every art or balance change — which is the whole point: when the game
changes, you re-run the pipeline instead of re-shooting by hand.

## Output contract

- **Vertical 9:16, 1080x1920, 60 fps H.264 + AAC is the master.** No
  landscape cuts (owner rule, 2026-12-03). GIF (20 fps, 480px wide) only
  for itch.io / repo previews.
- 7-30 s. Hook text on screen from frame 1, 5-8 words, bold white with a
  dark outline, centred ~30-38% down the frame, clear of platform UI zones
  (bottom 340-420px, right 140-180px, top 70-250px).
- One mechanic / one joke per clip. Something new on screen every 2-3 s.
  End on the payoff or a 1.5-2 s end card (logo lockup on black or over the
  final shot). Never open on a logo, menu, or slow pan.
- Real game audio, loudnorm'd to about -15 LUFS. The game's music is the
  content — never replace it with a trending sound.
- Encode: `out_range=tv`, `yuv420p`, bt709 tags, `+faststart`, crf 18-20.
- Every clip gets a permanent ID (`MKT-001`, `MB-001`, ...) and a version
  (`v7`). Feedback always names the ID. Keep a catalog index (ID, version,
  status, duration, hook, source take, preview GIF) and a `posted/`
  folder for clips that are already public — never rework a posted clip.

## Stage the take in-engine

Two proven staging methods. Pick by what the game already has.

### A. Scripted e2e take (preferred when the game has an e2e harness)

Write the clip as an e2e script and record the run:

- Record flags: `--record <raw.mp4> --audio --hide-test-name` (hide the
  e2e banner; record H.264+AAC, 48 kHz game audio).
- **No player teleports** after one optional opening teleport. One
  continuous flow; never cut from the finish back to the beginning.
- Drive the player with the harness's own verbs (`walk_to`, `look_at`,
  `press_key`, tool selects). Compute camera aims from geometry, not
  guesswork: probe terrain heights with deliberate `expect_height 0`
  failures (the failure prints the actual Y), and account for every
  offset between the thing you aim from and the thing you aim at (beam
  origin = pole plant spot + attach height; plant spot = camera +
  forward x 1.5 m — a 1.5 m offset at 30 m is a 3 m miss).
- Verify the take's success condition inside the e2e (`expect_survey_fix_valid`,
  `expect_terrier_state whining`, ...) so a broken take fails loudly
  instead of shipping a clip where the payoff never happens.
- Long or multi-location clips: record **segments** (one e2e per location,
  5-12 s each) and concat them in the cut. Segments make feedback cheap:
  re-shoot one segment, not the whole clip.
- Know your actors' speeds before staging chases/follows: a follower
  slower than the player's walk speed lags tens of metres behind and the
  payoff shot is empty. Either slow the player below the follower's speed
  or give the chaser its own follow system (target behind the player at
  follow distance, gallop speed, wall-aware steering fan: direct step,
  then fanned headings, skipping blocked/steep ground). Stage look-back
  beats so a chaser behind the camera is actually seen.
- Animals/NPCs that flee or wander: approach to 4-6 m, slow walk, look at
  the cluster centre (read home positions from the map entity files).
  Closer is funnier; a controlled scatter beats a static wide shot.

### B. Autoplay recorder (when the game has no scripted-take harness)

Add a `--record-demo <out.mp4>` mode to the game:

- Drive states programmatically (menu -> select -> play -> results -> win)
  and inject inputs into the game's own input snapshot each frame. The
  auto-player plays perfectly: fire the action when the judged timing
  error is inside a tight window (e.g. -35..+25 ms), match directional
  inputs to the target side, hold through HOLD notes, steer gently to
  centre. Perfect play is what makes the music/product read.
- Capture the render texture per frame and pipe raw RGBA to ffmpeg
  (libx264). Capture mixed audio with the engine's mixed-output processor
  (raylib: `AttachAudioMixedProcessor`, 48 kHz float stereo) to a raw
  file; mux at the end.
- **Hidden-window trap:** with no swap, `get_frame_time()` reads ~0 and a
  fixed-step accumulator never fills — the simulation freezes in whatever
  state an input edge flushed it to. Feed the accumulator wall-clock
  delta in the record loop so sim time runs real-time.
- Frame-size trap: the drawable can shift by a few rows mid-run and
  retina textures are 2x logical size. Normalize every captured frame
  (flip, resize to the pipe size) before writing, or ffmpeg dies on a
  partial packet at EOF.
- Pace by wall clock, not frame count: compute the 60 fps slot from
  elapsed time and duplicate the current frame to fill missed slots, so
  video time tracks game time even when capture runs at 25 fps.

## The cut (spec-driven, automatic)

One JSON spec per clip; one command records, voices, cuts, and indexes:

```json
{
  "id": "MKT-060", "version": "v6", "slug": "museum_bear",
  "e2e": "scripts/e2e/marketing_bear_sprint.e2e", "spawn": "valley",
  "hooks": [{"at": 0.0, "until": 4.0, "text": "There is a bear in my cozy game"},
            {"at": 19.2, "until": 21.0, "text": "Drawn to Scale", "style": "logo"}],
  "voice": {"provider": "edge", "id": "en-GB-MaisieNeural",
            "lines": [{"at": 0.5, "text": "There is a bear in my cozy game."}]},
  "sfx": [{"file": "marketing/sfx/bear_growl_real.wav", "at": 3.6, "volume": 1.0}],
  "music": {"file": "resources/audio/music_box.wav", "volume": 0.12},
  "fg_height": 1350, "trim": {"start": 1.0, "end": null}
}
```

Pipeline stages (ffmpeg + PIL; ffmpeg builds often lack `drawtext`, so
render hook text as PNG overlays):

1. **Record** (skippable with `--skip-record` when a composite raw exists).
   Treat "raw file exists + muxed" as success and print e2e errors loudly.
2. **Voice**: render each line (see ai-voiceover-voices), refuse literal
   `...` in text, auto-bump any line starting before 0.5 s.
3. **Mix**: VO + spec SFX over game audio at `game_volume` (default 0.55;
   0.9 when animal/ambient calls are the content), optional looped music
   bed with 1 s fade-in / 2 s fade-out, loudnorm -15 LUFS.
4. **Cut 9:16 big-crop**: blurred, darkened full-frame background; foreground
   scaled to `fg_height` (default 1350 = 70% of frame height) with
   `fg_focus` (0-1 horizontal focus, optionally time-varying
   `{from,to,at}` — escape the comma in `gte(t\,at)` or the filter graph
   splits). UI-critical clips use a lower `fg_height` (~1000) so nothing
   important is cropped. Wide compositions (song wheels, win cards) get
   per-segment `fg_height`/`fg_focus` — cut segments individually, then
   concat.
5. **Hooks + logo**: hook PNGs overlaid at `H*0.30-0.38`, non-overlapping
   in time. End title is a rendered lockup, not plain text: caps wordmark
   in white bold with dark outline, a gold rule with endpoint dots,
   `- choicehoney -` in gold beneath, at `H*0.62` (or centred on a black
   end card with tagline + URL + "DEMO OUT NOW"). Fade to black into the
   end card when the clip is a montage.
6. **Trim as an output option** (`-t` after inputs). As an input option it
   lands on the hook PNG input and trims silently do nothing — this bug
   shipped a 59 s "30 s" clip once.
7. **Outputs**: 9x16 MP4, GIF, storyboard sheet (10 frames), manifest with
   the real output duration. Update the catalog index and copy the GIF
   into the repo preview folder.

## QA before shipping

- Read the storyboard sheet. Every beat must read at thumbnail size; the
  payoff subject (bear, dog, tower, lava) must be visibly in frame — a
  chase where the chaser is behind the camera fails even if the audio
  sells it.
- Grab full-size frames at each beat boundary and at the end card; check
  hook overlaps, crop losses, and end-card framing.
- Audio: `volumedetect` per clip (mean about -17..-25 dB, max about
  -1.5 dB) and a spectrogram sheet when animal/ambient calls matter
  (verify calls land on their beats; verify music layers actually build).
- Things must be *seen to be believed*: if a subject is not in the frame
  grabs, it is not in the clip, whatever the e2e log says. Locate actors
  with a 360-degree pan probe recording instead of guessing positions.
- Artifact/attachment uploads cap at 50 MiB: ship a crf-24 recompress as
  the review copy, keep the full-quality file in the deploy folder.

## Feedback loop

Feedback arrives per clip ID ("060: bear not visible in the chase",
"059: closer, less dead air"). For each: re-stage only the failing
segment, re-record, re-cut as the next version, update the index row,
replace the deployed file, trash the superseded cut. Deploy folders keep
exactly one latest cut per ID (`vertical_9x16/`, `gifs/`, plus per-game
subfolders like `mailboy/`). Hold clips whose subject is mid-redo (e.g. a
waterfall being rebuilt) — ship the logo recut now, re-shoot when the
redo lands, and say so in the index row.

## Worktree hygiene

- Never record from the owner's checkout. Work in a temp worktree off
  `origin/main`; rebase before a recording round when the game changed
  (new shaders/models change the take). Resolve rebase conflicts by
  taking main's refined files for shared code and the branch's for
  marketing specs.
- Commit hygiene for the marketing branch: lowercase subjects, no `&`,
  <=72 chars; run the repo's e2e-placement and commit-message checks;
  run the visual tests your conflict resolutions touched.
- A rebase that changes gameplay systems (animal collision, render
  resolution) can break unrelated visual-test baselines. Verify whether
  a failure pre-dates your change before blessing new baselines; flag it
  to the owner instead of silently re-baselining a functional assertion.
