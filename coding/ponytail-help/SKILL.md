---
name: ponytail-help
description: >
  Quick reference for ponytail levels, skills and commands. One-shot display.
  Use for /ponytail-help, "ponytail help", "how do I use ponytail".
---

# Ponytail Help

Display this reference card when invoked. One-shot, do NOT change mode,
write flag files, or persist anything.

## Levels

| Level | Trigger | What change |
|-------|---------|-------------|
| **Lite** | `/ponytail lite` | Build what was asked, name the smaller option in one line. |
| **Full** | `/ponytail` | The smallest complete change, a check where the logic needs one, and a reply that names what was skipped and any risk. Default. |
| **Ultra** | `/ponytail ultra` | Also questions the request and pushes back before building. |

Level sticks for the session once set. This vendored copy has no plugin hooks, so no level persists between sessions; set it again in a new session.

## Skills

| Skill | Trigger | What it does |
|-------|---------|--------------|
| **ponytail** | `/ponytail` | Lazy mode itself: least new code, clear replies that name skipped work and risks. |
| **ponytail-review** | `/ponytail-review` | Quality review of a diff: bugs, security, load, missing tests, speed, what to cut. Each finding says what goes wrong and how to fix it. |
| **ponytail-audit** | `/ponytail-audit` | The same quality review for the whole repo, ranked. |
| **ponytail-debt** | `/ponytail-debt` | Harvest `shortcut:` comments into a tracked ledger. |
| **ponytail-gain** | `/ponytail-gain` | Measured-impact scoreboard: less code, less cost, more speed. |
| **ponytail-help** | `/ponytail-help` | This card. |

In Codex, this collection installs as a skill library behind an index skill:
name the skill ("ponytail review", "ponytail audit") or describe the job and
the index loads it. Claude Code uses the slash-command forms above.

## Deactivate

Say "stop ponytail" or "normal mode". Resume anytime with `/ponytail`.
`/ponytail off` also works.

## Configure Default Mode

Default mode is `full`. This vendored copy ships without the plugin hooks, so
there is no environment variable or config file to change it: start a session
with `/ponytail lite` or `/ponytail ultra` when you want a different level.

## Update

This copy is vendored in dotfiles/skillz at a pinned upstream commit (see
`THIRD_PARTY_NOTICES.md` there). To update it: fetch
`DietrichGebert/ponytail`, copy each `skills/<slug>/SKILL.md` over
`coding/<slug>/`, re-apply the recorded local modifications (this card's
plugin sections, the core skill's persistence wording, the gain card's
source line), refresh the `manifest.json` provenance and counts, then run
`bin/check_manifest_sync.py` and reinstall with `bin/install.sh`.

## More

Full docs + examples: https://github.com/DietrichGebert/ponytail
