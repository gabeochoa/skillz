# CORRECT — skillz (folder in dotfiles repo; ~/p/skillz symlinks here)

## Class (≥2 occurrences)
**Skill inventory hand-maintained in three places.** `manifest.json` counts, `MANIFEST.md`, `README.md` collection table must all be hand-edited per added skill: `e6ba1dd` removed checksum bookkeeping for this drift, `cf6b3a3`/`81e9909` each touched all three, and the current uncommitted 65→68 intake again edits manifest.json+MANIFEST.md+README.md+THIRD_PARTY_NOTICES.md.

## Fix (level + why not higher)
Lint/check (not generation): MANIFEST/README contain curated prose, regenerating them (architecture) would destroy it, so `bin/check_manifest_sync.py` derives counts/groups/slugs from `manifest.json skills[]` + the group-folder tree and fails naming the stale file. Commit `0470069` (dotfiles repo). Unit test `bin/tests/test_check_manifest_sync.py`.

## Proof
Checker passes on current (dirty, owner-owned) 68-skill tree; test proves exit 1 on the past-mistake shape (hand count 99 vs 1 real skill, all three docs stale) and 0 in sync. Owner's uncommitted intake files not committed here.

Rule table: `skillz/CORRECT-RULES.md` (created; folder had none).
