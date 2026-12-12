---
name: godot-reupload-defense
description: Protect a Godot game from clone-and-reupload scams: PCK and engine-fork hardening that buys time, asset watermarking plus an automated DMCA/DSA evidence packet, and storefront moves that beat scammers to market. Use for Godot export and release prep, theft-readiness audits, or when a stolen build shows up on itch.io, Steam, or an app store.
---

# Godot reupload defense

Distilled from Yasen Dinkov, "The Clone Wars: Defending Godot Games From
Reupload Scams", GodotCon Amsterdam 2026.
Video: https://www.youtube.com/watch?v=CNBdxjWf8Fo
Slides: https://talks.godotengine.org/media/godotcon-ams-2026/submissions/FTWX79/resources/The_Clone_Wars_l2ttTcs.pdf
Talk page: https://talks.godotengine.org/godotcon-ams-2026/talk/FTWX79/

## Core principle

You cannot make decompilation impossible. Anything you ship can be reverse
engineered given enough time. You can only make theft *expensive* and make
yourself *faster*: faster to every storefront than the scammers, and faster
to a takedown than they are to their next reupload.

In the speaker's words: this is not a tech problem, it is a marketing
problem. Scammers run automated scrape, recompile, inject (ads/malware),
reupload pipelines and have standing relationships with shovelware
publishers. They can ship your game to more stores, faster, than you can.
Godot makes it worse and better at once: the open, stock export model is
trivial to unpack with off-the-shelf tools, but the MIT license also lets
you ship a fork those tools do not understand.

Three overlapping trees, weakest to strongest:

1. **Technology** buys time against automated pipelines. Nothing more.
2. **IP / evidence** makes ownership provable in minutes, so a store can
   kill a clone fast under DMCA (US) / DSA (EU).
3. **Marketing** is the only real prevention: be there before the bots.

Prime targets are small, first-time, publisher-less indies who look
undefended. Looking defended is itself a defense.

## Pick a mode

- **Launch prep**: a release is coming. Work the "Cheapest 5 first" list,
  then deepen by risk.
- **Project audit**: check an existing Godot project against the three
  trees and report gaps as a checklist with file-level evidence (see
  "Auditing a project" below). Do not change project files unless asked.
- **Clone incident**: a stolen build was found. Jump to "Incident
  playbook". Speed beats completeness; file first, polish later.

## Tree 1: Technology (buy time)

- **Encrypt the PCK.** Export preset option with a key. The key ships
  inside your binary, so this only stops the most basic scrapers. Still
  turn it on: one checkbox filters out lazy automation. (Needs export
  templates built with the same encryption key; a stock-template export
  with the box checked does nothing useful. Verify by trying to open the
  exported PCK with a stock tool.)
- **Code-sign every build** (Windows/macOS). Value is not anti-clone: it
  removes SmartScreen/Gatekeeper install friction and creates timestamped
  evidence of authorship ("prior art") for later disputes.
- **Fork the engine.** Godot is MIT; ship on your own build. Even trivial
  internal renames break stock decompiler automation (the talk's example:
  rename `Node` to "Schmode" throughout a custom build). Stronger: hook
  real gameplay logic into the fork so a ripped PCK will not run on stock
  Godot. Budget for maintaining the fork across engine updates.
- **Move value server-side ("always online").** Hardest and most
  effective: serve assets from your server and hydrate at runtime; resolve
  score/game state server-side; keep core logic on a closed-source server
  and ship only the client. The talk's example: all dialogue served over
  HTTP. Small payload, and nobody can scrape or spoil the script from the
  build. Never use the symmetric model where client and server ship in the
  same binary; that hands over the logic. Weigh hosting cost, offline
  play, and player backlash before choosing this.
- **Language choice matters (Q&A).** Per the GDRE Tools author (the main
  Godot decompiler), C# compiled to Native AOT is currently the hardest
  target to reverse engineer; tooling for it is primitive. GDExtension by
  itself is not protection: it is just another decompilable binary.
- **Assume AI shortens every defense's half-life.** The speaker pointed an
  AI coding agent at his own hardened game (engine fork + GDExtension),
  walked away, and came back to it decompiled and reskinned. Spend effort
  on provenance and presence, which age well, over obfuscation, which
  does not.

## Tree 2: IP and evidence (prove it is yours, fast)

Goal: when a clone appears, producing a store-ready evidence packet takes
minutes, not days. Stores must comply with DMCA/DSA requests; your job is
to make the reviewer's job trivial. (Police reports do not get clones
removed. Store takedowns do.) This section is operational advice from the
talk, not legal advice.

- **Author/license marking in every file, as code, not comments.**
  Comments are stripped on export. Put name/license in a variable or
  constant in every source file. Best: actually use the value (seed for
  randomization, gameplay constant) so stripping it breaks the build.
  The speaker says he cleared this with legal as valid license marking;
  treat that as his claim, not a guarantee.
- **Watermark textures.** Options from the talk: overlay watermarks
  (usually recoverable, not always), crop-based watermarks (always
  recoverable, cost performance), invisible watermarks (he could not get
  them to survive Godot's import/packaging). Rule: **verify extraction
  from the final exported build**, not from source assets, before relying
  on any watermark. Tool linked in the talk: ShieldMnt/invisible-watermark
  (https://github.com/ShieldMnt/invisible-watermark).
- **Watermark audio.** `audiowmark` marks survived his compile test
  (https://github.com/swesterfeld/audiowmark). He also demoed a
  spectrogram watermark: license text rendered in a high-frequency band,
  barely audible, extractable later (SpectroTrace, linked in the slides).
- **Remember: games get sold for parts.** Stripped music/textures/models
  end up on asset stores and grey marketplaces. Watermark for that threat,
  not only for whole-game clones.
- **Automate the evidence playbook before you need it.** Write a script
  (his is PowerShell; anything works) that: unpacks/decompiles a build,
  extracts your planted seeds (license variables, texture/audio
  watermarks), and prints a ready-to-send `evidence.pdf`. Test it against
  your *original* build: if it gets hits on the original, it will get hits
  on clones, unless a thief scrubbed every seed. Keep the script and a
  known-good run on your original build next to the release artifacts.
- **Pre-draft the takedown packet per store** (Steam, itch.io, Google
  Play, App Store, others you ship to): original publication links/dates,
  code-signing record, `evidence.pdf`, contact. You want filing to take
  minutes at 2 a.m. in a panic.

## Tree 3: Marketing (be there before the bots)

The scam is a distribution race. Win the race and most clones never get
traction.

- **Reserve every storefront name/page before launch.** Steam, itch.io,
  GOG, Epic, Google Play, Apple App Store, and the easy-to-forget silos
  (Samsung Galaxy Store is separate from Google Play). You do not have to
  publish everywhere on day one; the name and page must already be yours.
  "Ship on itch, do Steam in a few months if it pops" is exactly the
  window scammers exploit.
- **Devlogs on a schedule.** Public, dated authorship trail plus your
  canonical channel to announce "that listing is fake, the real build is
  here."
- **Demos as a distribution channel** that point players at the real
  release and binaries, with one warning: secure the updater. Sign
  updates and pin official domains; a hijackable auto-updater ships the
  malware for them.
- **Community space early, even if tiny.** A Discord/subreddit/chat you
  actually update becomes early-warning radar (fans spot clones first)
  and a reporting army that mass-flags fakes and boosts the real listing.
- **Publish the music separately, first.** Put the soundtrack on
  YouTube/Spotify so it gets fingerprinted (for example YouTube Content
  ID). Then you get automated monitoring for where your audio/game
  surfaces, and audio matches double as fast takedown evidence against
  reuploads and asset stripping.

## Cheapest 5 first

1. Reserve every store page/name now. An afternoon of forms; closes the
   number one attack window.
2. License variables in every file + code signing. Near-zero cost;
   creates the paper trail.
3. PCK encryption on (with matching templates). One checkbox; filters
   lazy scrapers.
4. Soundtrack to YouTube/Spotify before the game. Free automated
   monitoring you would never build yourself.
5. Evidence script + pre-drafted takedown packets, tested on your own
   build. Turns a future panic into a formality.

Then, if the game warrants it: engine fork with renamed internals,
verified texture/audio watermarks, server-side dialogue/state/assets.

## Auditing a project

When asked to audit, gather evidence before opining. Typical checks
(adapt to Godot 3/4 and project layout):

- `export_presets.cfg`: is PCK encryption enabled per preset, and are
  custom templates (built with the key) actually used?
- Export templates: stock or custom fork? If fork, what was changed, and
  does any gameplay depend on it?
- Source: sample scripts across folders for author/license *variables*
  (not comments). Report coverage honestly, for example "present in
  3/40 sampled files."
- Assets: any watermark tooling/config in the repo? Has extraction been
  tested against an exported build (look for test scripts/notes; if none,
  flag as unverified)?
- Network: what, if anything, is server-resolved (scores, state, assets,
  dialogue)? Is any server code shipped inside the client binary?
- Release folder/repo docs: evidence script, takedown packet, store
  reservation list, soundtrack links (Content ID), community/devlog links.

Report as three checklists (Technology / IP / Marketing) with pass, gap,
and cost-to-fix. Separate "verified in the exported build" from "present
in source only." Do not silently harden anything during an audit; propose
diffs only when asked.

## Incident playbook: clone found

1. **Preserve.** Screenshot/record the listing (URL, seller, price, date),
   download the clone build if safe to do so in a sandbox/VM, hash it.
   Do not run an unknown build on a daily-driver machine; assume malware.
2. **Prove.** Run your evidence script against the clone build; attach
   the seed hits. If you never built the script, manually decompile with
   GDRE Tools and hunt for your license variables, watermarks, identical
   assets/code. This is why Tree 2 is done *before* launch.
3. **File.** DMCA/DSA takedown with the host store first (fastest lever),
   then other stores/search/socials hosting it. Include original
   publication proof + `evidence.pdf`. File everywhere the clone appears,
   including asset stores if it was sold for parts.
4. **Tell your players.** Post in devlog/community: that listing is fake,
   do not download it, here is the real link. Ask for reports/flags, not
   harassment of the thief.
5. **Close the gap.** Which store did they beat you to? Which seed got
   scrubbed? Patch the checklist, reserve the missing storefronts, add
   seeds before the next release.
6. Do not negotiate with or pay the reuploader. Store process and your
   paper trail are the remedy.

## What does not work (per the talk)

- PCK encryption alone (the key is in the binary).
- GDExtension or obfuscation plugins alone (another binary; AI agents
  chew through them).
- Comments as license proof (stripped on export).
- Binary hashing / hoping stores auto-detect clones (injection defeats
  hashes; no "Content ID for games" exists, only per-asset/music
  fingerprinting).
- Waiting to expand to other storefronts until the game is popular.
- Police reports as the removal mechanism.

## Tradeoffs to surface, never decide silently

- **Moddability vs security.** Hardening makes a game hard to mod. The
  GDRE Tools author cites roughly 90% greater 5-year retention for games
  with significant user-generated content: max lockdown can cost more
  revenue than clones do. Also, thieves often do not need full reverse
  engineering, just one place to inject ads/malware. Pick a point on the
  scale deliberately; state the choice and its cost in any plan.
- **Always-online** trades protection for hosting cost, offline play, and
  player goodwill. Partial moves (dialogue, scores) often get most of the
  value.
- **Engine fork** trades safety for maintenance burden on every engine
  update.
- Every tech measure is a delay with a shortening half-life (AI-assisted
  decompilation). If effort is scarce, fund Trees 2 and 3 first.

## Links

- invisible-watermark: https://github.com/ShieldMnt/invisible-watermark
- audiowmark: https://github.com/swesterfeld/audiowmark
- SpectroTrace (spectrogram images in audio): linked in the talk slides
- GDRE Tools (Godot decompiler; know your enemy, and use it to test your
  own exports): search "GDRETools/gdsdecomp"
- Victim postmortems cited in the slides: r/gamedev and r/godot threads
  (Steam game resold on consoles; itch.io game renamed to a #1 App Store
  clone; front-page itch game reuploaded to Steam; decompiled game on
  Google Play; Steam game's code and art copied to Google Play)

Not legal advice. Takedown mechanics (DMCA/DSA) vary by store and
jurisdiction; follow each store's current process.
