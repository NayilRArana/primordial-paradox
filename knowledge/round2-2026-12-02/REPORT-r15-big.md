# R15 Percy big enemy sprite, run 2: report

Date: 2026-12-04. Lane: orchestrator inline plus ART-JOBS driver.
Sheet: game/sprites_src/enemies/percy_big.png, 192x80, 3 frames of 64x80.

## Verdict up front

DONE. Percy as the boss ENEMY now uses the large 64x80 enemy format,
the same scale family as morgan_navy_big. The sheet is real new art,
not a recolour: an ART-JOBS edit job redrawn from the accepted boss
stance Percy, converted with the per-figure palette method that wired
Morgan and the boss stance, and judged ACCEPT at source level and at
wired level. It is played in game in the Percy battle, whole figure,
front facing, with trident and flintlock.

## What changed

- knowledge/round2-2026-12-02/art/percy_stance_crop.png: the right
  figure of boss_stance_r3.png (128x112), the edit source. Top colours
  navy (0,64,88), ginger (228,92,16), gold, skin.
- ART-JOBS edit job r15-percy-big-a: front-facing full-body redraw,
  navy uniform, ginger beard, steel trident in one hand, black
  flintlock in the other. Output art/r15_percy_big_a.png.
- Judge verdicts, both ACCEPT:
  - judge-r15-percy-big-a, Meta ACCEPT and Gemini ACCEPT (full body,
    trident, flintlock, ginger beard, navy uniform, no armour).
  - judge-r15-percy-big-wired, Meta ACCEPT and Gemini ACCEPT on the
    wired sheet beside the source (hair, face, coat, both weapons
    recognisable and matching in all 3 frames).
- tools/make_percy_big_r15.py (new): converts the accepted source
  with make_r3_art.build_battle_big at (64,80) using
  PERCY_BOSS_PALETTE, nes_check gated, writes the source sheet, the
  sidecar and the datafiles mirror. sha256 source and mirror both
  c0f026e1e18a6ae72f198696e7b03de7efafc7742178137f55ea3f0b4414d519,
  nes_check ok, 8 colours.
- game/sprites_src/enemies/percy_big.png and percy_big.json: the new
  sheet (old November sheet hash ccaba7c2... pinned as refused in
  the test). The draw path needed no code change:
  pp_battle_draw_enemy_big in pp_battle_director.gml already draws
  the big sheet first, and enemy id percy resolves to percy_big via
  the _big suffix in data/ui_layouts.json, with no battle_sprite
  override in data/enemies/all.json. The new test pins this path.
- tests/test_r15_percy_big.py (new, 8 tests): size and sidecar,
  hash pin and mirror match, nes_check, every frame inside its
  64x80 box with feet near the floor anchor, wardrobe colours in
  every frame, steel trident shaft run and black flintlock in every
  frame, beard below hair on the face, draw path resolution.
- tools/play_r15_big.py (new): guarded driver, crafts slot 2 at
  (23,36), steps through the boss intro into the battle menu, and
  captures r15-big-battle frames. Small party sprite percy_battle.png
  (24x32, hash f07830fb from run 1) is untouched; it stays clean at
  strip level (strip C Meta ACCEPT) and is only used once Percy is
  recruited. Zander's sprite and all other accepted art untouched.
- knowledge/round2-2026-12-02/contact-r15-percy2.png: source and
  wired sheet at 4x beside the real in-game battle frame.

## Checks run

- .venv/Scripts/python.exe tools/make_percy_big_r15.py: nes_check
  True, 8 colours, wrote 192x80, hashes match.
- pytest tests/test_r15_percy_big.py plus test_final_battle,
  test_r15_percy_battle, test_battle_room_sprites: 51 passed,
  4 xfailed.
- Full suite: 3376 passed, 3 failed, 49 skipped, 61 xfailed,
  9 xpassed in 861s (pytest-r15big.log). The 3 failures are the
  known baselines, each re-verified isolated this run: counterpoint
  1 passed, meta_client 1 passed with PP_META_REASONING unset,
  osm 1 passed under system python.
- Audits: check_data all pass, check_assets_complete 0 missing,
  check_text_fit 2785 strings 0 offenders, audit_gml_calls 1035
  functions 0 problems, audit_xref 0 errors 9 warnings.
- Build: BUILD PASS via tools/integration_build.py, installed into
  output/PrimordialParadox, art hash verified c0f026e1 in the build.
- Playtest: tools/play_r15_big.py EXIT 0, saves sha256 identical
  before and after (43af6e5464ec, f988f82b6218, c7abeb250a1f),
  no game process left, music 6 and hit 9 in the log. Vision on
  r15-big-battle-14.png: battle menu, Percy large and front facing,
  whole figure inside the frame, navy uniform, beard present,
  trident and flintlock visible. Caveat, stated honestly: at 1x in
  game the whole screen carries a dither pattern, so the ginger
  beard reads pale there; at 4x on the sheet the beard is clearly
  ginger (124 to 128 ginger pixels per frame). Frames 11 to 13 are
  mid wipe transition layers, not the settled battle screen.
- Pine: r2-r15big-final, all 3 shards completed, EXIT=0
  (pine-r15big.log, zip 38,752,287 bytes, 245 files, 1 upload
  ConnectionError carried on attempt 2). Per-shard pass counts are
  not printed in this log, so no total is claimed here.

## Acceptance

- New art via ART-JOBS from the boss stance Percy: yes.
- Large 64x80 enemy format like morgan_navy_big: yes, same frame
  size, same builder, same palette method.
- Judge ACCEPT on the wired sheet: yes, Meta and Gemini.
- Contact sheet source beside in-game 4x: contact-r15-percy2.png.
