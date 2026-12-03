# Round 2 final report, round 7 run, 2026-12-03

Round 7 did only the three coordinator items in the BRIEF Round 7 orders. Nothing else was redone. No em or en dashes anywhere.

## What round 7 shipped

1. Morgan pirate hat (R23): the tricorn fill is pure black (0,0,0), the same colour as the black sky areas of the real battle backgrounds (bg_battle_ship_deck, bg_battle_corridor), so the hat vanished in game and only the white feather showed. The source hat colour (32,32,32) snaps to palette black, and the hat is one large black connected component (266 px in frame 2, 314 black px in frame 0 top band). Fix in tools/make_r3_art.py: outline_black_garments() draws a 1 px light grey outline (#BCBCBC, already in the pirate palette) around any black component of 100 px or more whose top sits in the top third of a 64x80 frame, only into transparent pixels, then re-enforces the per-tile colour limit. Black fill and red coat are untouched. Wired frame 0 now has 95 outline px in the top band. Vision on contact-r7.png: hat clearly recognisable with visible outline on both the dark sheet and on bg_battle_ship_deck, feather attached to the hat, not floating. PASS.
2. Boss stance hair (R14): Percy source ginger is (173,80,35), which snapped to dark brown (80,48,0) because PERCY_BOSS_PALETTE had no ginger. Added ginger #E45C10 (228,92,16), the nearest NES entry. Wired Percy now has 598 ginger px, 396 in the top 40 rows of his half. Zander source blond is (247,212,146), closer to skin (240,208,176) than to gold, so hair speckled between skin and gold. Added pale blond #F8D878 (248,216,120) to ZANDER_PALETTE. Wired Zander now has 389 pale blond px, 366 in the top 40 rows of his half, and skin dropped from 1031 to 737 px overall. Both boss halves quantise at max_colours 9 now. Vision on contact-r7.png: Percy hair and beard solid ginger, not dark brown; Zander hair one solid pale blond, not speckled. PASS.
3. Lost black audit: scanned every PNG under game/sprites_src (138 with black pixels) and every *_big battle sheet (42 sheets, frame by frame). The pirate hat was the only large black head garment: the next largest top-third black components are Morgan navy cap band at 50 px and boss stance at 80 px at the feet. navy_sailor_big has a 201 px black component but at y69 to 79 (boots at the feet, not a head garment). Portraits carry black hair but are drawn on the light dialogue UI. No other sprite has the lost black bug. The audit is now a test (test_no_other_battle_sheet_has_unoutlined_large_top_black) so it cannot regress silently.

Side fix found by the targeted test run: rerunning tools/make_r3_art.py rewrote percy_ow_r3.png back to the stale 16 tall target and clobbered the R5 16x24 sheet, breaking tests/test_quay_collision.py. That file was restored from HEAD, its mirror in game/datafiles/art was recopied, and make_r3_art.py now skips r07-percy-ow (OWNED_ELSEWHERE, owned by tools/make_r5_percy.py) so a rerun can never clobber it again. The first Pine run in this round zipped the tree while Percy was clobbered, so it was killed and rerun clean as r2-r7-final2. The installed build in output/PrimordialParadox was rebuilt after the restore: output/PrimordialParadox/art/percy_ow_r3.png and morgan_pirate_big.png md5 match game/sprites_src.

## Gates (command output)

- Targeted locally: tests/test_r7_art.py plus test_r4_art.py, test_quay_collision.py, test_r3_wire.py, test_quay_flow.py: 59 passed, 1 failed (the Percy clobber above). After the restore and skip fix: test_r7_art plus test_r4_art plus test_quay_collision: 22 passed.
- Pine r2-r7-final2: exit 0, shard 0: 876 passed, shard 1: 1208 passed, shard 2: 990 passed, total 3074 passed, 0 failed (pine-r7b.log, arananet pine data/results/offload-r2-r7-final2-*.json).
- check_data: all files pass. check_assets_complete: 0 missing.
- Build: BUILD PASS via tools/integration_build.py (build-r7.log), installed into output/PrimordialParadox, PrimordialParadox.exe present, art md5 verified against game/sprites_src.
- Judgement: vision on contact-r7.png (source beside wired 4x, plus pirate on the real ship deck battle background). All three items PASS as quoted above. No playtest run this round: the BRIEF Round 7 orders limit the round to the three items plus Pine, build, commit, contact sheet and DONE.md, and say do not redo anything else.

## Row outcomes

- R14: DONE (boss stance ginger and pale blond fixed, vision PASS; the earlier DONE* caveat about hair colour is closed).
- R23: DONE (pirate hat outlined and visible on the real battle background, vision PASS; the earlier DONE* caveat about the hat is closed).
- All other rows: unchanged from the Round 6 close. R07 DONE*, R27 DONE*, R28 DONE* (CI external blocker: Nayil pushes), R29 DONE*.
- DONE.md created: no row is TODO or PARTIAL.

## Spend

No image or judge jobs through the ART-JOBS driver this run (all changes are deterministic code conversions; vision judging was the orchestrator reading contact-r7.png). Pine r2-r7-final2: compute 0.0462 USD plus LLM 0.3515 USD in the pine ledger, plus the killed first attempt. Spend stays under the 32 USD estimate in BUDGET.txt. The killed Pine attempt and the rerun are both recorded here.

## Nayil must do

1. Push the local commit, then read CI through the GitHub API (R28 external blocker, unchanged).
2. Look at contact-r7.png (boss stance row, pirate row, pirate on the ship deck background row).

## Evidence files

- knowledge/round2-2026-12-02/TRACKER.md, FINAL-REPORT-R7.md (this file), DONE.md
- knowledge/round2-2026-12-02/contact-r7.png, make_contact_r7.py
- knowledge/round2-2026-12-02/pine-r7b.log, build-r7.log
- tools/make_r3_art.py (outline_black_garments, ginger and pale blond palettes, OWNED_ELSEWHERE skip), tests/test_r7_art.py
- game/sprites_src/enemies/morgan_pirate_big.png, game/sprites_src/boss/boss_stance_r3.png
