---
name: posting-indie-games
description: Posts an indie game online the right way for each platform — clip craft, the safe-area audit for burned-in text, 12 reel templates including the direct-CTA format, caption/upsell/hashtag rules, and a parallel multi-platform posting workflow. Use when posting a game clip, GIF, screenshot or trailer, when asking for GIF vs video, hashtags, captions, or how to make a Reel / TikTok / Short in the top indie style, when cutting a gameplay clip for X, Threads, Bluesky, Instagram, TikTok, Reddit, or itch.io, or when a clip's text is getting covered by the phone UI.
metadata:
  version: 0.2.0
---

# Posting Indie Games

Post clips, not trailers. One surprising mechanic, shown first, in a short vertical video with a big hook on screen in the first 1-2 seconds.

## The master format

Short MP4 video (H.264 + AAC) is the master format everywhere except itch.io itself.

Cut two masters from one 15-30 second take:
- **Landscape 16:9, 1920x1080** — X, Bluesky, Threads, Reddit.
- **Vertical 9:16, 1080x1920** — TikTok, Instagram Reels, Threads.

Keep the original 16:9 file too. Do not post a TikTok-watermarked export anywhere else.

GIFs are the format only on itch.io: cover 630x500, under 3 MB, 3-5 seconds, plus 2-3 GIF screenshots. Everywhere else, a GIF is a low-quality silent looping video — MP4 is sharper, smaller, keeps sound, and loops.

Bluesky and Threads do not reliably animate an uploaded GIF — a GIF upload on Bluesky renders as a static first frame, and on Threads GIFs are GIPHY-only on text-only posts. Post MP4 there.

TikTok and Instagram take no GIFs at all.

## The clip

- **Length:** 7-30 seconds. 15-30 seconds is the safe default; 7-15 second looping clips punch above their weight.
- **Hook in the first 1-3 seconds.** Never start on a logo, a title card, a menu, or a slow pan. Start mid-action, on the payoff.
- **One moment, one mechanic, one joke per clip.** Do not cram a trailer into a feed post.
- **Something new on screen every 2-3 seconds.** A cut, a zoom, a new object, a sound effect.
- **End on a clear beat or CTA frame.** Do not rely on a seamless loop on Bluesky, which does not loop.
- **Capture at 60 fps** when the game allows it — rhythm timing blurs at 30 fps under compression.
- **Design muted-first and sound-rewarding:** the beat or action must read with the sound off, and the game's own music must be loud with the sound on. Do not replace the game's music with a trending sound — it masks whether the game is in sync, and business accounts are limited to commercial sounds anyway.
- **Stage the take if needed** — a denser scene, extra objects, exaggerated effects — so the 15 seconds are packed. Do not falsely advertise what the player will not experience.

## Safe area — the rule that overrides everything else

On a 1080x1920 vertical clip, burned-in text lives **only in y 350–1280**
(about 18%–67% from the top). Everything else is covered by the phone UI:

- **Top, y < 350 — BLOCKED.** Phone status bar plus the app's top UI
  (TikTok Following/For You tabs, Reels top bar, Shorts header).
- **Bottom, y > 1280 — BLOCKED.** The bottom third: caption, action
  buttons, progress bar. No text, no characters, no actions down there.
- **Right edge, ~180 px — BLOCKED in the middle band.** The like /
  comment / share rail sits on the right side; keep text clear of it.

This corrects the earlier guidance in this skill (clear the top 70–250 px),
which was proven wrong: a clip with all its text at y ~190–320 shipped
and is blocked on mobile (see Diagnosed failures, Dec 10 dog clip). The
350 px top margin is the measured-safe number on a real phone, not a guess.

**Audit every clip before posting.** Extract ~15 frames across the clip,
shade the blocked zones red with the safe band marked, and build one
contact sheet. Look at the sheet: **any burned-in text touching red =
re-cut before posting.** The check takes ~10 seconds with ffmpeg
(`drawbox` for the red zones + green safe-band lines, `tile` for the
sheet); the gate is a human look at the sheet, not an automated pass.
No clip posts until the sheet is clean. This is a pre-flight checklist
item, not a suggestion — the dog clip below is what happens without it.

## The 12 templates

Evidence base: Aubrium's 600+ viral indie-dev Reels study (Oct 2026) —
tutorial 24% of viral reels (24x followers in views), voiceover over
footage 20% (23x), montage 16% (26x), screen recording 6% but 46x;
before/after 5% (19x), list 3% (25x). Hooks: curiosity gap 31% (20x),
bold claim 14% (22x), question 12% (24x), transformation tease 8% but
36x. 84% never show a face; no-face travelled 26x vs 13x with a face.
93% put text on screen. Fast pace travelled 30x vs 21x medium.
Rules for all of them: 9:16, 7–30s, hook text on screen from frame 1
(9–12 words), no face, game's own audio loud, one mechanic or idea per
Reel, fast pace (new thing every 2–3s), end on action not a static card.

- **T1. "Things about my game that just make sense"** (listicle).
  0–2s hook line on screen; then one beat per 2–3s, each a small
  surprising truth about the game with its own text line. ~13s. Series
  format — vary the list each time (part 2, part 3).
- **T2. "I added [exact thing]" — name the item first.** 0–1s: the new
  thing doing its thing, full frame, text naming it (9 words, in the
  9–12 band). 1–6s context sped up; 6–12s payoff replayed slow.
  One new thing per Reel, never bundle two.
- **T3. POV surveyor / POV hook.** 0–2s: the player's-eye view with
  "POV: …" text. Then fast cuts of the view doing the thing, payoff
  at the end. POV hooks are rare (1%) but reached 79x — high upside,
  not a rule.
- **T4. Transformation tease — "how it looked before".** 0–2s: the
  before state (blank/grey/early). 2–6s: it being built/drawn, fast.
  6–10s: the finished thing. ~10s. Needs real early footage — do not
  fake the before with a filter. Transformation tease is the
  furthest-travelling common hook type (36x).
- **T5. One-mechanic tutorial — "how to X in 10 seconds".** Numbered
  steps on screen, one per shot, payoff at the end. Most re-usable
  template — same structure per mechanic. Optional quiet voiceover,
  one sentence per step, but keep on-screen text (mute) and game
  audio; voiceover adds, it never replaces text.
- **T6. "Send this to your player 2".** A Reel designed to be sent to
  one specific person outperforms one designed to be liked. Two
  characters/moments, coziest shots, a two-player joke as the text.
  The point is the send, not the like.
- **T7. Curiosity gap — "the X in my game aren't real".** A hook that
  is a lie resolving into the actual mechanic ("neither is the water.
  or the map. — it's all drawn while you play"). Only use it if the
  claim is true of the game.
- **T8. "What should I add next?" — comments decide.** Three quick
  options, numbered on screen, one per shot; "top comment wins. I'll
  build it." A comment machine, not a showcase — only post it when
  you actually intend to build the winner, then post the follow-up
  Reel building it. The follow-up is the second half of the template.
- **T9. Cozy listicle — "3 things that make this game cozy".** Same
  shape as T1 but vibe-anchored ("1. the water sounds like water").
  Keep the list to things actually in the game today — no
  aspirational items.
- **T10. The satisfying loop — no words.** One continuous 10–15s shot
  (a line unspooling, a ride top to bottom), no cuts, game audio
  only, game name at the very end. Lowest effort template — one trim,
  one caption — and the one most likely to be watched twice.
- **T11. Steam page is live — "this is what my game looked like at
  the beginning".** Early footage → the game today, fast cuts →
  Steam page / title card: "and today the Steam page is live!"
  ~10–12s. ONLY once the Steam page is actually live — no wishlist
  CTA until then. Split it into two posts (announcement, then a
  follow-up with the Steam link) so the caption stays short.
- **T12. Direct CTA — "stay 30 seconds and you'll change an indie
  dev's life".** The highest-converting format in one creator's
  500-video run (see Wishlist math below): a direct, personal ask
  for the wishlist / bio-link click, faceless with text on screen
  over gameplay — never a talking head. Gated on a live Steam page,
  and used sparingly (~1 in 10 posts, or on milestones only) — it
  stops working if every post is an ask. The ask must be true and
  specific; "copying the link can literally change an indie dev's
  life" is the shape, not a script to repeat verbatim.

## The top-Reels cut (2026-11-28 research)

- **Cold-open on the payoff, then replay it.** Do not play chronologically.
- **Worked example — the 13-second cartography duck clip:** cold-open on the duck taking off (0-1s) with the hook on screen, then cut back to a 1.5-2x sped-up flyover, pond, duck appears, takeoff again slowed to about 0.75x for the first wingbeats.
- **Text:** bold white with a black outline, 5-8 words maximum, on screen from frame 1, inside the safe band (y 350–1280 on 1080x1920 — see Safe area above). Keep it clear of the right rail (~180 px) as well.
- **Punch in about 110%** on the reveal moment. Add a second line late, for example `"wait for it…"` then the punchline `"he can fly??"` — only if the footage actually shows it.
- **Put the game name and the CTA only in the last 1.5 seconds** — and
  inside the safe band, not the bottom third.
- **Prefer capturing vertically in-engine.** Cropping a 16:9 frame to 9:16 keeps only about 607px of width and loses the sides; a blurred-fill canvas that keeps the full frame is better than a hard centre crop. A centre crop is a fallback, not the default.

## On-screen text and caption

- **Burn the hook into the video.** The first frame is the thumbnail.
- **Caption:** one line, the hook in plain words, then a question that invites a reply.
  - Example: `"I added ducks to my cartography game… and they immediately took over the pond 🦆"` / `"What animal should I add next?"`
- **Name the genre in the first line** when the game is not obvious from the clip — for example `"rhythm game, 90s office, deliver mail on the beat"` — not the backstory.
- **Every caption MUST carry the upsell.** A game link on Bluesky /
  Facebook / YouTube (description), and a "link in bio" / "play free —
  link in bio" line on Instagram / Threads / TikTok. No post goes out
  as just a one-liner + hashtags. (Dec 4, 2026 audit: 11 of 16 posts
  shipped without it — that is the failure this rule exists to stop.)
- **CTA:** use the frictionless one for the platform the game is actually on. For an itch.io browser game: `"Play free in your browser — no download."` Only say `"Wishlist on Steam"` when a live Steam page exists and has been checked — a viral clip with no live page produces no tracked wishlists.
- **Hashtag order:** the lead tag goes first in every caption (for
  choicehoney, `#gamedev` first — standing rule). Never describe all
  of a studio's games with one adjective that does not fit all of
  them ("not all of them are cozy").

## Hashtags

Few, specific, and mostly for humans now. Hashtags no longer drive reach on X.
- **X:** 1-2 maximum. More can deboost the post.
- **Instagram:** maximum 5 per post or Reel.
- **TikTok:** 2-3 relevant.
- **Threads:** 1 topic tag per post.
- **Bluesky:** 1-3 specific ones, used as feed facets.

Core set for indie games: `#indiegame #gamedev #indiedev #indiegames`
Weekly event tags: `#ScreenshotSaturday` (post early Saturday UTC, stay about an hour to reply), `#WishlistWednesday`, `#ShowMeSunday`.
Add one niche tag that fits the look or genre, for example `#lowpoly`, `#cozygames`, `#rhythmgame`, `#pixelart`, `#roguelike`, `#webgame`. Avoid `#fyp`, `#viral`, and `#gaming` alone — too broad to rank in.
Do not paste a block of hashtags. Rotate a small set per post.

## Per-platform specifics

| Platform | Ideal length | Format | Link |
|---|---|---|---|
| **X** | 15-30s, under 60s to loop | 16:9 1920x1080 MP4, free max 140s / 512 MB | Link in first reply + pinned post; test link-in-post with UTM and judge by itch plays, not likes |
| **Threads** | Under 60s, ideally 15-45s | 9:16 1080x1920, feed crops taller than 4:5 to 4:5 — keep key action and text in the central 4:5 area; max 5 min / 1 GB | Link in post or reply, and in bio |
| **Bluesky** | 15-60s | 16:9 or 9:16 MP4, max 10 min / 300 MB, 300-char post limit, 1 video OR up to 4 images, never both | Link in the main post — links are not suppressed here |
| **Instagram Reels** | 5-25s performs best, stay under 3 min for discovery | 9:16 1080x1920, max 5 hashtags | Link in bio only — captions are not clickable |
| **TikTok** | 15-30s | 9:16 1080x1920, loops count as views | Link in bio |
| **Reddit** | 30-60s | Native MP4 or GIF, 16:9 1920x1080, 15 min max | Link in a comment, not the title or body; say you are the dev |
| **itch.io** | Cover GIF 3-5s, trailer 30-90s | Cover 630x500 GIF under 3 MB, GIF screenshots | The page itself is the destination; game jams are the single best visibility lever on itch |

## Posting one clip to many platforms (the workflow)

A single clip to 7 platforms takes ~80 minutes when run sequentially
in one worker and stalls on every approval nobody is watching. The fix
is three phases, with the browser legs in parallel:

- **Pre-flight (mandatory):** safe-area audit passed (contact sheet
  clean, no text in the red zones); video + cover under the workspace;
  base caption only (no upsell — the per-platform upsell is appended
  per platform); content slug with a distinctive caption phrase so
  the dashboard groups it; decide live (approvals tapped as they
  come) vs scheduled (publishes pre-approved at schedule time).
- **Phase A — scripted legs (~1–3 min):** post the fast platforms by
  API/CLI (Instagram, Threads + the Threads link reply), verify each
  by read-back, never retry a publish blind — a failed or timed-out
  publish may already be live, so read back before any second attempt.
- **Phase B — browser legs, all IN PARALLEL (~4–5 min, longest leg
  wins):** one browser task per platform, launched at once, not one
  after another. Cloud browser for Bluesky / YouTube / Facebook;
  the user's own Mac browser only for the platforms that block the
  cloud browser (X, TikTok) — and only with that specific use
  approved. Never the user's Mac browser for Facebook.
- **Phase C — register, sync, push (~2 min):** log every live post ID
  in the tracker (idempotent — re-running skips entries that already
  exist), run the collector so the dashboard shows the new group,
  commit + push. Verify the group shows on the dashboard, then send
  the live links.

**Wall clock, best case (user present, all first-try): ~8–10 min.**
Under 5 minutes is a stretch goal, not a promise — it needs the CLI
approvals pre-approved at schedule time *and* every browser leg
first-try *and* a clean TikTok sign-in; Facebook alone is 3–4 min.
The two levers that matter are parallel browser legs (sequential legs
are the 80 minutes) and approvals (every publish needs its own fresh
approval card; an unattended run stalls on the first one).

**Failure workarounds (all verified Dec 10, 2026):**
- **X 403:** never open the compose URL directly — it 403s. Open the
  home page first and open the composer from there. Still 403 → leave
  for a live retry, report plainly, do not retry in-run.
- **YouTube sign-in rejected in the cloud browser:** stop the leg,
  report it, use the Mac-browser fallback (needs explicit approval
  for that specific use). Check the account before entering any
  password — a saved login for the wrong Google account is the usual
  cause.
- **TikTok verification stall:** password accepted, then the "Verify
  it's really you" email dialog never advances to a code-entry step.
  Do NOT loop retries — report it and stop. It needs a live sign-in
  session with the user. Verify the account handle before entering
  any code (a verification email greeting the wrong handle has
  happened).
- **Instagram approval latency:** the publish approval card is the
  single biggest time sink in an unattended run. Pre-approve it or
  run live. Instagram also enforces a daily publishing limit per
  account.

## Wishlist math (calibration, not a promise)

One creator's 500-video run (Sticky Feet, @kennethchanny, Dec 2026):
475 days, 500 videos, 10,630+ Steam wishlists — about 21 wishlists
per video. His top 3 video types: (1) direct CTA (T12 above) — the
best converter, hundreds of bio-link clicks, but it decays with
overuse; (2) viral before/after (T4) — 4M+ views on his best, huge
visibility, so-so conversion; (3) a good game demo — "a great game >
the best video", and the most important of the three.

Calibration for a 100k-wishlist target: at ~21 wishlists per video,
100k is roughly 4,700 videos. A broader-appeal game can beat that
rate, but the target needs either much better per-video conversion or
a genuine viral hit — the direct CTA plus a live Steam page are the
two levers that move the rate. And the demo is the conversion engine:
a store/itch page with no downloadable build is the bottleneck no
video format fixes.

Caution: his top 3 is a highlight reel (one 4M-view video out of 500),
not a median. The Aubrium 600-reel medians above are the honest base.
And the 90-second talking-head format he used does NOT transfer to a
small faceless account — 84% of viral dev reels never show a face, and
no-face travelled 2x further. Take the substance (CTA, before/after,
demo-first), not the format.

## Cadence and timing

- **X / Bluesky / Threads:** 2-3 times a week minimum, 3-5 if sustainable. One great clip beats five filler screenshots.
- **TikTok / Reels:** 2-3 times a week, same vertical master re-cut with a different hook or angle.
- **Reddit:** 1 post per sub per 2 weeks to 1 month, staggered across subs, never the same clip in 4 subs within an hour. Use the weekly showcase threads for routine progress.
- **Best times** are contested between studies — safest starting guess is Tue-Thu 9am-12pm in the audience timezone; TikTok also does well Sat 7-10pm. Test both and use your own analytics after that.
- **itch.io:** update the page and post a devlog on each meaningful beat — demo launch, new song or level, jam entry.

## Branding — keep studios separate

- Keep each studio's accounts, posts, and profile photos separate.
  Do not post one studio's games as another, or vice versa.
- A profile photo, once set on an account, is not changed or copied
  to other accounts without an explicit say-so.

## When NOT to use this skill

- For a full trailer, a press kit, or a Steam page — use those as separate deliverables, then cut clips from them with this skill.
- For posting on Facebook Pages or in Groups — that has its own account, suspension, and moderation history; check that context first.
- For a game with no playable build or no live page yet — set the itch page up first (cover, 3-5 GIF screenshots, tags, short description naming the genre in line 1, playable browser build tested), then post.

## Common failure modes

- **Bare link, or screenshot + link, with no motion** → lead with motion, always. This is the top mistake in the indie guides.
- **Trailer instead of a clip** → logo-first and cinematic-first posts die in-feed. Cut the clip out of the trailer.
- **Sound-dependent hook, or silent first 3 seconds** → fails the muted test. Burn the hook text in and make the beat visible.
- **TikTok watermark on a Reel or X post** → deprioritised. Export clean masters, never re-upload a watermarked export.
- **Same clip spammed across subs or platforms in one hour** → crosspost spam, removals, bans. Stagger it.
- **No CTA, no tracking, no pin** → no link in bio, pin, or reply, and no UTM, so you cannot tell which post drove plays. Pin the best clip + link to the profile.
- **Unreadable cover or first frame at thumbnail size** → shrink the itch cover to browse size and check the title still reads; dark, low-contrast art disappears.
- **Chasing big streamers first** → fit beats size. Mid and small creators in your genre convert better.
- **Text in the blocked zones** → the whole hook invisible on mobile. Safe-area audit before every post (see Safe area above).
- **Caption without the upsell** → the post cannot convert even if it travels. Every caption carries the upsell, no exceptions.

## Verification

Before posting, check every deliverable: `ffprobe` the vertical file is `1080x1920`, the landscape file is `1920x1080`, duration is `7-30` seconds, and the hook text is readable on the first frame at phone size with the sound off. **And the safe-area audit contact sheet is clean** — no burned-in text in the red zones.

After posting, judge by itch plays via UTM, not by likes. A 10k-view clip should produce some measurable itch traffic — if it produces zero, the CTA or link is broken, not necessarily the clip.

Bad success: a clip that looks good in the editor but starts on a logo, has no text on frame 1, or crops the payoff out of the 9:16 centre crop. Re-cut it before posting.

## Diagnosed failures

- **2026-11-28, cartography duck clip:** the first 9:16 export was a hard centre crop of a 1280x720 landscape file. It kept the duck (centre-framed) but threw away the sides. The top-Reels research the same day says do not crop 16:9 to fill — capture vertically in-engine or use a blurred-fill canvas instead. Centre crop stays as a fallback only.
- **2026-11-28, same clip:** the first caption draft said `"Wishlist on Steam"` — the game has no confirmed Steam page. Corrected to `"Play free in your browser"` for itch.io. Check the live page before writing any wishlist CTA.
- **2026-12-10, dog clip safe-area failure:** ALL the clip's burned-in text sat at y ~190–320 (hook, location labels, dialogue) and the "DRAWN TO SCALE - choicehoney -" end card at y ~1580–1720 — both inside the mobile-UI blocked zones. The clip shipped to all 7 platforms before anyone checked. This is the evidence for the safe band (y 350–1280) and the mandatory pre-post audit. The old "clear the top 70–250 px" guidance in this skill was wrong and is superseded.
- **2026-12-10, YouTube cloud sign-in rejected:** the cloud browser offered a saved login for the wrong Google account and Google rejected it. Lesson: verify the account before entering any password; the fallback is the user's Mac browser with explicit approval.
- **2026-12-10, X 403 in a scheduled run:** the compose URL 403'd; the live retry the same day worked by opening the composer from the home page. Lesson: scheduled runs cannot reliably reach the user's Mac browser; X posts need a live run or a pre-approved live retry.

## Worked example (choicehoney) — Gabe's studio, Dec 2026

Choicehoney is Gabe's games studio (Mailboy, a rhythm game; Drawn to
Scale, a first-person cartography game). JunoWorks is Juno's studio —
keep the two brands and accounts separate.

- **Accounts (verified live Dec 2026):** X `@choicehoney_gg` (dedicated;
  personal is `@loominginvoice` — never post choicehoney as the
  personal account), Bluesky `@choicehoney.bsky.social`, Instagram
  `choicehoney.games`, Threads `choicehoney.games`, TikTok `@choicehoney`,
  YouTube `@choicehoney-games`, Facebook Page "Choicehoney games"
  (61597078235712). Profile photo is a pixel-art portrait of Gabe with
  Lady — do not set it on any account until Gabe says so.
- **Caption rules (standing):** `#gamedev` FIRST in every caption; every
  caption carries the upsell (game link on Bluesky / Facebook / YouTube,
  "link in bio" / "play free — link in bio" on Instagram / Threads /
  TikTok); never describe all choicehoney games as cozy; no "Wishlist
  on Steam" CTA until the Steam page is live.
- **Runbook + script:** `~/workspace/choicehoney-posting/POSTING-PLAYBOOK.md`
  and `post_clip.py` — `audit` (safe-area contact sheet), `post` (IG +
  Threads via CLI, prints browser briefs), `briefs`, `register` (tracker
  entries), `sync` (collector + dashboard). Registry lives in
  `~/workspace/game-telemetry/social_collect.py`; push via
  `push_game_telemetry.py`, never `git push`.
- **Routes:** Instagram / Threads via CLI; Bluesky / YouTube / Facebook
  (Business Suite) via the cloud browser; TikTok / X via the user's Mac
  browser only (cloud browser is blocked: TikTok sign-in broken, X 403).
  Never the user's Mac browser for Facebook.
- **Dec 10 dog clip (the worked run):** 1080x1920, 14.9s, caption "My map
  game has a dog now 🐕 / He follows me everywhere. He whines if I stop
  petting him. Okay okay. More pets." + `#gamedev #indiegame #cozygames
  #indiedev` + per-platform upsell. Scheduled 4 PM run took 80 min
  (sequential legs, IG approval wait, YouTube sign-in rejection, live
  retries for X and TikTok); all 7 platforms live by ~6:12 PM. The
  clip itself is the safe-area failure case above.

## What changed in v0.2.0 (2026-12-10)

- **Safe area corrected and made mandatory.** The old top clearance
  (70–250 px) was proven wrong by the Dec 10 dog clip; the rule is
  now y 350–1280 on 1080x1920 with a pre-post contact-sheet audit.
- **Templates added.** T1–T11 distilled from the Nov 28 reel-template
  research, plus T12 direct CTA from the Dec 10 Kenneth Channy
  review (gated on a live Steam page, sparing use, faceless only).
- **Upsell hard rule added.** Every caption carries the upsell
  (Dec 4 audit: 11 of 16 posts shipped without it).
- **Multi-platform workflow added.** Three phases, parallel browser
  legs, failure workarounds (X 403, YouTube sign-in trap, TikTok
  stall), honest timing (~8–10 min best case; <5 min a stretch goal).
- **Wishlist calibration added.** 500 videos → ~10.6k wishlists
  (~21/video); 100k needs better conversion or a viral hit.
- **Choicehoney specifics moved** into the Worked example section;
  the generic rules above it apply to any indie game.
