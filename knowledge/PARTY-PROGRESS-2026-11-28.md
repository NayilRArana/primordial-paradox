# Party lane progress 2026-11-28

## Files changed (backups: <name>.bak-20261128-party)
- data/characters/party.json: added `roster` (zander start; konrad, hadrian, percy by recruit_flag; percy names actor and scene quay_percy_spare)
- data/flags.json: added konrad_recruited, hadrian_recruited (percy_recruited already existed)
- data/ui_layouts.json: battle party gets a 4th row PERCY (y16) and a 4th party sprite row (y128)
- game/scripts/pp_battle_director/pp_battle_director.gml: pp_party_member_joined; pp_battle_party_slots skips members not joined
- game/scripts/pp_overworld/pp_overworld.gml: pp_party_actor_recruited; pp_overworld_actor_new does not place a recruited member's actor (Percy gone from the bridge, flag is saved so Continue keeps him gone)
- tests: test_battle_draw.py (4 layout rows, roster asserts, new hook test), test_battle_room_sprites.py, test_final_battle.py (names row), test_make_battle_bg.py (4 rects)
- data mirrored with tools/sync_data.py; maps/all.json and scenes untouched

## Verified
- check_data passes; test_battle_draw, test_make_battle_bg pass.
- 20 other failures in the party/battle/demo/palette set are pre-existing (identical with the old layout): demo_overlay, demo_cut_180, scene_palette_set, test_final_battle weapons/trident, etc.
- Existing mechanics: percy_recruited set only by quay_percy_spare; kill scene does not set it; pp_save_new_game builds a fresh ledger (flags reset); flags persist in saves; save is overworld only.

## Not verified yet
- Real build and play (party panel, spare, save, Continue). Limit: battle panel fits 3 portraits (a 4th member needs a narrower step). Percy POWER falls back to Tide Step.
- Ember call 1 done (edge cases: guard double recruit = idempotent flag; save only on overworld); log not yet written.

## Update (build and play)
- Igor build under the lock succeeded (data.win produced, icon error only); exe, data.win and datafiles copied into output/PrimordialParadox.
- PLAY NOT DONE: tools/play_encounter_walk.py was refused by the idle gate (codex.exe automation running); no --force used. No screenshots exist in output/party_play. To prove: stop codex.exe, run play_encounter_walk.py --only quay_gull (panel should show ZANDER only), then spare Percy, save at a map entry, title, Continue, and check Percy in panel and absent from the bridge.
- Ember log written to knowledge/polish_ember_log_party.md (2 calls).

## Update 2 (user report: Percy not in party after Continue)
Investigating real save file and path; see below.
Root cause: user's save pp_save_01.json (01:04) has flags only scene_s0_quay, scene_s0_carpark, map southampton_town_quay spawn start, bosses_spared 0. The spare scene sets percy_recruited then starts credits that return to the title; saves only happen on map entry or save points, so the flag was never written. Fix: pp_flow_credits_start writes a save (pp_save_write with _from_scene) when percy_recruited is set. Rebuilt, installed. Headless roster simulation passes; scripted play of full spare not run.
