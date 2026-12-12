---
name: ai-voiceover-voices
description: >
  Add AI voiceover to short-form game clips: which TTS providers and fake
  character voices to use (TikTok ottsy catalog, Edge TTS, macOS say), how
  to audition and lock a distinct voice per clip, and the writing/mixing
  rules that keep VO from ruining a clip (read only on-screen lines, never
  start before 0.5 s, never literal ellipses). Use when a clip needs a
  voice, when choosing or changing a voice, when a voice sounds wrong or
  duplicated, or when wiring TTS into a video pipeline. Pairs with
  game-video-generation.
node: cli
---

# AI Voiceover Voices

Fake beats polished. The voices that work on short-form game clips are
character voices with obvious artifice — TikTok meme voices, a little-kid
voice, a butler — not clean neural narration. A polished announcer reads
as an ad; a fake funny voice reads as a person posting their game.

## House rules (non-negotiable)

1. **VO reads only the on-screen lines.** If it is not burned into the
   frame as hook text, the voice does not say it. Hook text and VO lines
   are the same strings, timed to the same beats.
2. **Never start VO before 0.5 s.** A line at t=0 gets clipped by players
   and platforms. The pipeline auto-bumps early lines to 0.5 s.
3. **Never write a literal `...`** (or `…`). TTS reads it aloud as "dot
   dot dot". The pipeline refuses lines containing it. Write the pause
   into the timing, not the text.
4. **A distinct voice per video.** Duplicates get flagged instantly
   ("005 has duplicate voice"). When a voice must change, change the
   later clip, keep the earlier/posted one.
5. **Time lines to visual beats**, not to a metronome: opener on the
   cold-open frame, each line on its segment's first clear frame, nothing
   over the end card. Dead air between lines is filled with the game's
   own audio (animal calls, music layers), never with more talking.
6. Short lines. One breath each. The hook is 5-8 words; the VO line is
   the hook plus at most a short tail.

## Providers

### TikTok voices via ottsy (primary)

Free TikTok TTS catalog at `https://ottsy.weilbyte.dev/api/generation`:

```python
import json, ssl, base64, urllib.request
ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
req = urllib.request.Request(
    "https://ottsy.weilbyte.dev/api/generation",
    data=json.dumps({"text": text, "voice": voice}).encode(),
    headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, context=ctx, timeout=30) as r:
    d = json.loads(r.read().decode())
assert d.get("success") and d.get("data")
open(out_mp3, "wb").write(base64.b64decode(d["data"]))
```

Proven catalog (voice id -> character, where it landed):

| Voice id | Character | Landed on |
|---|---|---|
| `en_us_001` | "Jessie" — the official TikTok voice (Kat Callaghan), instantly recognizable | curtain-reveal hero clip |
| `en_male_cody` | earnest young male | sightline/firetower clip |
| `en_male_funny` | goofy comic male | waterfall clip, Mailboy song clip |
| `en_male_deadpool` | wisecracking antihero | before/after minimap clip |
| `en_us_ghostface` | horror-movie whisper | spooky night walk clip (locked: "ghostface for the monkey one for sure") |
| `en_male_ukneighbor` | chipper British neighbour | boss-vistas clip ("voice is perfect") |
| `en_male_jarvis` | dry AI butler | volcano clip |
| `en_male_ukbutler` | formal British butler | farm-animals clip |
| `en_us_006` | flat American female | bear clip v4 (replaced by Maisie, see below) |
| `en_male_trevor` | laid-back male | dog clip |
| `en_male_wizard` | fantasy narrator | raptors clip |

Rejected after audition: `en_male_narration` ("Male Narrator" — too
polished), `en_male_jomboy` ("Game On" — didn't land), polished neural
voices in general, PlayAI voice clones. `Jery Garcia` is listed in some
catalogs but 500s/unavailable via ottsy — do not plan on it. The Chinese
TikTok English voice is the same `en_us_001` family sound; there is no
separate "Chinese" English voice to chase.

### Edge TTS (Microsoft, via `edge-tts` CLI)

```bash
SSL_CERT_FILE=/etc/ssl/cert.pem edge-tts --voice en-GB-MaisieNeural \
  --text "There is a bear in my cozy game." --write-media vo.mp3
```

- `en-GB-MaisieNeural` — the little-kid voice. Used on the posted duck
  clip; the owner explicitly asked to bring it back for the bear chase
  ("go back to the little kid voice") even though that duplicates a
  posted clip. Owner's explicit pick beats the dedupe rule.
- Edge voices skew polished; Maisie is the exception because the kid
  register reads as a character, not an announcer.

### macOS `say`

```bash
say -v Fred -o vo.aiff "I released the mooring line."
ffmpeg -y -i vo.aiff -ar 48000 -ac 1 -codec:a libmp3lame -q:a 4 vo.mp3
```

- `Fred` — flat robot dad voice; locked on the blimp clip ("005 is funny
  keep it"). macOS voices are the most "fake"-sounding of all and cost
  nothing; audition them before paying for anything.

## Audition workflow

1. Render the clip's actual first line (not a test sentence) in 4-6
   candidate voices across providers.
2. Judge on: fake character > polish; intelligibility at phone-speaker
   volume; comedy fit with the mechanic. A voice that makes the line
   funnier wins over a voice that sounds better.
3. Lock the winner in the clip spec (`"voice": {"provider", "id",
   "lines"}`) so re-cuts keep it. Record locked picks and rejections in
   the clip's notes — re-auditioning a settled voice wastes a round.
4. Check the catalog of already-used voices before locking: one voice
   per video across the whole set, including posted clips.

## Mixing

Game audio stays present under VO; the mix is part of the joke (animal
calls, music layers, splash sounds land between lines):

```bash
# VO lines delayed to their beats, over game audio, loudnorm -15 LUFS
[0:a]volume=0.55[bg];            # 0.85-0.9 when game audio is the content
[1:a]adelay=500|500[v0];
[2:a]adelay=8500|8500[v1];
[bg][v0][v1]amix=inputs=3:duration=first:normalize=0,
  loudnorm=I=-15:TP=-1.5:LRA=11[af]
```

- `normalize=0` on amix: default normalization ducks the game audio
  every time a VO line starts.
- Spec SFX (growls, dings) ride the same graph at their beats, volume
  ~0.9-1.0; ambient beds (music box) loop at ~0.12 with 1 s fade-in /
  2 s fade-out.
- Verify with `volumedetect` (mean about -17..-25 dB, max about
  -1.5 dB) and a spectrogram when a sound effect must land on a visual
  beat.
- Captured game audio from a mixed-output processor is 48 kHz float
  stereo on macOS raylib — mux at `-ar 48000`, not 44100, or every beat
  drifts 8.8% slow against the picture.

## Writing lines that survive TTS

- Punctuation is pacing: commas and periods become pauses; exclamation
  marks mostly do not raise energy in fake voices — shorten the line
  instead.
- Spell out symbols the voice would mangle ("[F]" -> "press F" only if
  the hook shows it; otherwise cut it).
- Numbers: write "8 songs" as "eight songs" if the voice stumbles;
  most catalog voices handle digits fine — audition decides.
- Names of in-game places are fine; real brands and platform names are
  not hook material.
- If a line needs a second sentence to make sense, the clip needs a
  second hook, not a longer line.
