# TODOs

Open follow-ups for the skill collection. Game-side findings from the
2026-12-01 3D skills audit are filed in the game repos
(cartographer `docs/plans/todo_post_demo.md`, pharmasea
`docs/active/todo.md`, mailboy `TODOS.md` #95-96).

## 3D game skills (2026-12-01)

- [ ] **Real motion-sequence proof:** `motion_stability_check.py` is
  proven on synthetic sequences only. Capture a locked-camera
  consecutive sequence from a game (Mailboy #95 adds the capture mode;
  Cartographer vegetation transitions are the other candidate) and run
  the tile/pop gate on it.
- [ ] **Cartographer screenshot lighting run:** run
  `lighting_measure.py --batch` on fresh park/valley/islands captures
  (`scripts/capture_map_review.py`) with per-biome lit/shadow/anchor
  boxes; the 2026-12-01 proof covered Mailboy and PharmaSea frames
  plus Cartographer terrain/models/cards.
- [ ] **PharmaSea fresh pub captures:** replace the existing E2E
  lighting frames in the batch spec with fresh day/night
  interior/exterior shots straddling the roof/light rect handoff.
- [ ] **Spike criterion decision:** `terrain_audit.py` uses an
  isolated-cell spike criterion (ridge-safe on real heightmaps); the
  blueprint formula was `>3 * local_median_grad`. Revisit if a real
  spike slips the isolated test.
- [ ] **Provenance embed allowance decision:** grounding uses
  `max(0.15 m, 30% of height)` sunk allowance (embed-by-design rule)
  instead of the blueprint's flat [-0.15, 0.05]. Confirm this is the
  intended contract for centre-origin packs.
- [ ] **Clean-room numeric provenance:** species/rock/bark tables
  follow the blueprint's exact values. If strict clean-room requires
  independently derived numbers, re-derive the tables from public
  botanical/geological references and diff.
