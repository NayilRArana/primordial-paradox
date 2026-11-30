# Who edits what (2026-10-27): two Claude agents beside the Hermes gamedev cards

Nayil, 2026-10-27: start Claude agents on a full working battle and on the level design pass for the first rooms, and make sure they do not edit the same files as the gamedev cards.

## BATTLE agent owns
game/scripts/pp_battle_commands, pp_battle_director, pp_battle_text, pp_dodge_arena, pp_dodge_recipe (and their .yy files); data/enemies/*, data/encounters/all.json, data/patterns/all.json; specs/07, 08, 09, 18; tests with battle, fight, knife, dodge, encounter in the name; tools/capture_first_fight.py, tools/capture_talk_fight.py and new battle capture tools; knowledge/BATTLE-*.md; output/battle_full_2026-10-27/. It is the only agent allowed to add scripts or objects, and so the only one that changes game/PrimordialParadox.yyp.

## LEVEL agent owns
data/maps/* (all.json, ship_sample*.json and the rest); tools/map_audit.py, tools/make_*_tiles.py, tools/make_exterior_maps.py, tools/osm_to_map.py; data/tile_classes_*.json and the tile data it needs; knowledge/MAP-AUDIT.md and level notes; tests with map, tile, overworld world, arrival in the name; output/level_pass_2026-10-27/. Minimal GML edits only inside game/scripts/pp_map*, pp_map_tile and pp_overworld (collision, triggers, the room's own data); no new scripts or objects.

## Hermes gamedev cards own (neither agent edits these)
game/scripts/pp_talk_live and tools/ai_bridge.py and data/talk/* (TALK-BUDGET-12S, PP-TALK-CACHE); data/meta_bake.json and the bake tools (BAKE-REBAKE); tools/play_demo.py, data/demo/*, the nightly capture and the video (Recut nightly); knowledge/DEMO-*.md; audio files and data/audio.json (musician lane); docs and the submission kit.

## Shared rules
1. The demo route must keep working: data/demo/run_001.json is a recorded tape of key presses for the route (title, crawl, drive, Town Quay gate, dock office, boarding, first fight, TALK fight). Geometry and flow it depends on stay put, or the tape and its tests are updated in the same change and the manager is told. Add, do not replace.
2. One compile at a time. Before running tools\run.ps1 -Compile -SkipChecks (Igor), take the lock: mkdir D:\Temp\pp-build.lock (atomic). If it exists, wait 60 seconds and try again, up to 15 minutes; remove the folder when the build ends. Also require 2 GB of free RAM first (the PC is nearly full); if it never frees up, stop and report.
3. Commit only your own files through Shared\projects\arananet\manager\guard\lane_commit.py with an explicit path list, never git add -A, never an override. HEAD drift (exit 8): rerun at once. A lane lock error: wait a minute and rerun. The consequential-change gate: stop and report what it wants.
4. No em dashes or en dashes in anything written or committed. No secrets. Keep temp files on D: (TEMP=TMP=D:\Temp\hermes-tmp).
5. Save a PROGRESS.md in your output folder after every milestone. The harness stops an agent after about 40 tool calls; the manager can resume you from that file.
