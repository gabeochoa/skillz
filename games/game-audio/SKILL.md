---
name: game-audio
description: Use when adding or fixing sound in any engine: audio buses and effects, volume sliders, too many sounds, combat audio with hundreds of enemies, sounds clipping or distorting, 3D sound too quiet or not panning, reverb zones not working, occlusion, adaptive or interactive music (layers, stingers), music loops with gaps, SFX that repeat, import settings, or conditioning AI-generated music, SFX and voice. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Audio (engine-agnostic)

Adapted from `scenario-godot-audio` (Scenario Labs, MIT) — the expert
knowledge distilled out of its Godot-specific implementation. The Godot
original proves each claim live in Godot 4.7.2 with measured numbers; this
version keeps the numbers and the checks, and leaves the API calls to your
engine.

At expert level, the mix is designed as data and then measured. Bus
layouts, music transitions and voice limits are written as specs. Every
claim gets checked with numbers read from the mixer, since an agent cannot
listen. Experts spend more effort deciding which sounds not to play than
on playing them. That is the core of combat audio.

## Stance (the expert delta)

1. **Measure headless; do not trust a "no sound" warning.** A headless
   build may use a dummy audio driver that is silent through the
   speakers — but it still mixes in real time at 44.1 kHz. Peak meters,
   capture effects and recorders all work there, and a −24.08 dBFS file
   reads −24.07. For timing, render offline sample-exact; real-time
   recordings start about 0.2 s late.
2. **Good combat audio comes from not playing sounds.** Cap each sound
   type, keep about two plays within a radius, and cull by distance
   before spending a voice. Measured with 200 enemies firing at 10 Hz:
   the naive mix peaks at +32.4 dBFS before the limiter, while a
   32-voice pool with caps peaks at +8.5.
3. **Watch out for synchronous starts.** With a hard cap and no cooldown,
   all voices start on the same tick and end together. The mix then
   pulses in bursts. A per-type cooldown of 25 ms plus randomized takes
   spreads them out, and the peak drops to −13.9 dBFS.
4. **Write music as a transition table and audit every reachable pair.**
   An unlisted pair is not a hard cut: in the original it waits for the
   next beat, then fades the source out over about one beat. Audit the
   table and list the missing pairs.
5. **Put hold on the transition that leaves the clip you want to come
   back to.** With hold on the transition into the stinger, all 6
   variants went silent after the stinger. Hold belongs on the earlier
   transition, the one that leaves the interrupted clip.
6. **Route everything through named buses, and reference them by name.**
   Create Music and SFX buses first. A player whose bus is renamed falls
   back to Master and plays there; it recovers once the name is restored.
   Audit scenes for players on Master or on missing buses.
7. **Measure spatial audio on the real curve.** With the original's
   defaults (unit size 10, max +3 dB), a 3D source is flat from 1 m to
   7 m, drops 3 dB at 10 m and 21 dB at 80 m. A low-pass removes a
   further 22 dB of 8 kHz at 20 m. Reverb-area masks default to off, so
   area reverb overrides do nothing until the mask is set.
8. **Condition generated audio before import, and verify it on the loaded
   resource.** AI MP3s arrive hot (one test file: −8.4 LUFS, peak
   +0.99 dB) with silent padding. Normalize long files with two-pass
   loudness normalization. Level short one-shots by peak, because
   loudness normalization missed its target by 3 LU on a 0.5 s hit.

## Establish first

| Input | Why it changes the plan | Default if not given |
| --- | --- | --- |
| Platform (desktop, mobile, web) | web may play in a sample mode that bypasses bus effects | desktop |
| 2D or 3D, listener | player type, unit size, max distance | 3D, camera listener |
| Peak simultaneous sources | pool size, caps | 200 enemies, 32 voices |
| Music style (rhythmic, ambient) | bar or beat exits versus immediate, BPM import | rhythmic, 4/4 |
| Asset source | conditioning: AI or a sound designer | AI files, conditioned |
| Middleware (FMOD, Wwise) | native nodes versus plugin banks | native engine audio |
| Loudness targets | per-kind LUFS | −18 LUFS SFX, voice and music; −24 ambience |

## Workflow

1. **Buses as data.** Build the layout from a spec, save it, and reload
   it in a fresh process. GATE: layout audit returns no flags, and a
   hard limiter is on Master after the reload. A slider at 0.5 sets
   −6.02 dB, and the output drops 6.02 dB.
2. **Import settings.** Set loop, BPM and beat count on the loaded
   stream, not just in the import text. GATE: music has loop, BPM and
   beat count set on the loaded stream, and the import audit returns no
   flags.
3. **Generated assets.** Trim silence, level the file, convert SFX to
   mono. GATE: a loudness spread under 1 LU per kind, no lead silence,
   and a loop seam with a lag of 0 samples.
4. **SFX variation.** Use a randomizer with 3 or more takes, pitch in
   semitones and a volume offset. GATE: no repeats over 24 plays, all
   takes used, and the measured pitch within the set range.
5. **Voices.** Use a voice pool with per-type limit, radius, radius
   limit, cooldown and max distance, plus priority stealing. GATE: on
   the 200-enemy burst, live voices stay within the cap, the node count
   stays flat, and the peak before the limiter is under 0 dBFS. Then open
   the waveform sheet and look at it.
6. **Space.** Listener first: in 3D with no current camera or listener,
   every 3D player is silent. In 2D without a listener the viewport
   center hears: put a listener on the player. Then unit size, max
   distance, area mask = on for room buses, and occlusion (one ray at
   play time for shots, an occluder volume for long emitters). GATE: one
   current listener; every positional player on a named non-Master bus;
   measured levels per distance, left/right balance, and an 8 kHz drop
   of 12 dB or more when blocked.
7. **Music.** Build the interactive stream, audit it and save it. Use
   synchronized stems for layers. GATE: an offline render shows each
   switch on its bar or beat, and the stinger returns to the held clip.
8. **Mix states keyed on game state.** Example: mute ambience above 5
   engaged enemies and move the combat mix in about 1 s. Write the state
   as a function of the game, not of the audio (e.g. 0 engaged:
   ambience −6, music −8; up to 5: ambience −12, music −6; above 5:
   ambience −80, music −4). GATE: for 0, 3 and 8 engaged, each bus
   reaches its target within the fade (measured exact at 0.25 s). Do not
   toggle buses by hand for silence: the engine disables a silent bus
   after a few seconds by itself.
9. **Render the mix.** Record a deterministic offline render. GATE:
   48 kHz output, two seeded renders with identical hashes, integrated
   loudness inside the target, a true peak under −1 dBTP, and a
   spectrogram that you open.

## Numbers

| Value | Measured or source | Relative to |
| --- | --- | --- |
| 3D level, flat region | 1 to 7 m at 0 dB, −3 dB at 10 m, −8.9 at 20, −14.8 at 40, −20.7 at 80 (500 Hz) | inverse model, unit size 10, max +3 dB |
| Distance low-pass | none at 10 m; 8 kHz a further −22 dB at 20 m, −29 at 40 m | defaults 5000 Hz, filter −24 dB; 0 disables it |
| Pan, 5 m to the right | L −16.0 / R −10.0 dB | panning strength 1.0 times project 0.5 |
| Linear slider | 0.5 is −6.02 dB; mute under 0.05 | measured |
| Pool | 32 voices, ring of players | measured |
| Radius rule | keep about 2 plays per radius | "rule of two and a half" |
| Combat peak before the limiter | naive +32.4, pooled +8.5, tuned −13.9 dBFS | 200 enemies, 10 Hz, 2 s |
| Occlusion | 8 kHz −58 dB through a 1 kHz low-pass; occluder 20 kHz to 800 Hz in about 0.5 s | measured |
| Loudness targets | −18 LUFS SFX, voice, music; −24 ambience; true peak −1 dBTP | starting points |
| Short-sound threshold | under 3 s, peak level to −3 dBFS | loudness normalization missed by 3 LU on 0.5 s |
| Master | never above 0 dB; work in −60 to 0 dB | audio buses doc |

## Quality gates

- **Measurable:** a clean layout audit; a clean interactive-music
  audit, with no missing reachable pairs; a clean import audit; a clean
  scene scan (no players on Master, no missing streams, area mask set
  where an area overrides the bus). On the stress burst, the peak before
  the limiter is under 0 dBFS, live voices are at or under the cap, and
  the node count is stable. Per file: loudness within 1 LU of target,
  true peak at or under −1 dBTP, lead silence under 0.01 s for
  one-shots. Loop seams show lag 0.
- **Visual:** a waveform contact sheet of naive, pooled and tuned stress
  renders, and a spectrogram of the mix. Open them and look for walls of
  clipping, periodic bursts and missing switches.
- **By ear (the user):** musicality of transitions, repetition feel,
  reverb naturalness. Say so; do not claim it.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| One player per enemy, play on every shot | +32 dBFS wall, limiter pumping, 200 live voices | voice pool with caps, radius rule, cooldown |
| A cap without a cooldown | Mix pulses every clip length | cooldown 25 ms or more, randomized takes |
| Reverb zone does nothing | Room bus reads −200 dB | area mask on for players |
| Bus renamed in the layout | Player falls back to Master, ignores the slider | keep names stable; scan the scene |
| Hold set on the transition into the stinger | Music silent after the stinger | hold on the transition leaving the held clip |
| Trusting the import text | Loop still off in game | check the loaded stream's loop and BPM |
| Loudness normalization on a 0.5 s hit | −21 LUFS instead of −18 | peak-level short sounds |
| Music as WAV, SFX in stereo | Large builds, wasted mono fold | compressed music, mono SFX |
| Awaiting "finished" on looping audio | Code hangs | "finished" fires 0 times in 1 s on a looping 0.2 s clip, once without loop |
| No current listener in 3D | Every 3D sound silent, no error | a current camera or listener |
| Two pitch-randomization properties set | The second silently overwrites the first | one property: 2 semitones is a 1.1225 pitch factor; all variation defaults to 0 |
| Footstep timer tested with == | No steps at all: 0 in 10 s | `timer <= 0.0`, then `timer += interval`: 28 steps |
| Limiter on Master | Deprecated warning | hard limiter, ceiling −1 dB |
| Bus effects on web | No reverb or filters in the browser | stream playback for those players |
| Ogg made with a native vorbis encoder | Loop wraps 32 samples late (8.0007 s file) | libvorbis or MP3 with a gapless header; check the loop seam |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_audio` Python toolkit, GDScript AgentKit code
(`SfxPool`, `music_builder`, `audio_meter`), `AudioStreamPlayer` /
`AudioEffect` / `AudioStreamInteractive` API calls, and headless `godot`
test runs. What remains is the part that transfers: the voice-pool math,
the bus discipline, the spatial curves, the transition-table audit, and
the loudness targets. If you later adopt a specific engine, re-attach
that engine's API to each check — the numbers don't change.
