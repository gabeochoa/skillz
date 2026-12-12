# Correct rules

| Rule | Enforcer |
|---|---|
| manifest.json skills[], MANIFEST.md, README.md counts and the group-folder tree must agree; never hand-count in a second place without running the check | `bin/check_manifest_sync.py` (also `python3 -m unittest discover -s bin/tests`); error names the file to fix from manifest.json |
| Tracked content must be safe to publish | `bin/public_check.py` (existing) |
