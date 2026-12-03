# Lane r3-wire brief. Repo is the cwd. Work only there. Combat and art lanes are DONE and ended; you own their files now.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-wire.md. Write it early.

You own ONLY these paths:
- game\scripts\pp_overworld\pp_overworld.gml
- game\scripts\pp_battle_director\pp_battle_director.gml
- data\enemies\all.json
- data\schemas\enemies.schema.json
- data\encounters\ (any files there, for battle background names)
- the Percy boss intro file(s) you find by searching for PERCY SKYE or Reincarnation of Poseidon under game\scripts\ (name them in your report)
- tests\test_r3_wire.py (new)
- knowledge\round2-2026-12-02\REPORT-r3-wire.md

Tasks, all from REPORT-r3-art.md and REPORT-r3-combat.md:
1. Percy overworld sheet: PP_PERCY_SHEET at pp_overworld.gml line about 2022 points at percy_ow_v2. Point it at the new percy_ow_r3 sheet (game\sprites_src\chars\percy_ow_r3.png, 128x16, 8 frames of 16x16, already in the art index via the mirror). Keep the fallback behaviour.
2. Morgan navy to pirate transform sprites. pp_battle_enemy_big_name in pp_battle_director.gml uses the enemy row battle_sprite field, else id plus suffix. Add an optional sprite field to the phase def in data\schemas\enemies.schema.json, make the phase crossing in pp_battle_director.gml swap the enemy battle_sprite to the phase sprite when present, set Morgan battle_sprite to morgan_navy_big and his phase (60 percent) sprite to morgan_pirate_big in data\enemies\all.json. Both sheets are 192x80, 3 frames of 64x80, already indexed. The transform dialogue, patterns and Zander line already exist; only the sprite swap is missing.
3. Percy boss intro stance image: draw game\sprites_src\title\boss_stance_r3.png (256x112) on the PERCY SKYE Reincarnation of Poseidon intro screen you find. Keep the title text and timing.
4. Battle backgrounds: the new strips bg_battle_deck_night_r3 and bg_battle_quay_dusk_r3 are indexed. Point the encounters that used bg_battle_deck_night and bg_battle_quay_dusk at the _r3 names in data\encounters\. Sizes are identical (256x112) so nothing else changes.
5. Tests in tests\test_r3_wire.py: Percy macro points at percy_ow_r3; Morgan row and phase sprites name indexed sheets; phase schema accepts sprite; encounter bg names resolve to _r3 strips; stance image is drawn in the intro file (string check on GML).

Acceptance: tests\test_r3_wire.py passes, tests\test_r3_combat.py and tests\test_schemas.py still pass, tools\check_data.py passes. Paste output. End report with: what changed per file, exact check, result.
