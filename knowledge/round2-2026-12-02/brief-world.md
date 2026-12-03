# Lane world brief. Repo is the cwd. Edit ONLY files you own.

Rules: No em or en dashes anywhere. No git reset/checkout/stash/clean. Never run tools\make_ship_interior.py, make_style_b_places.py, make_quay_town.py, wire_s1_approach.py. Never run art\verify_portraits.py or any script that overwrites portraits. Script files only, no inline python -c/heredocs. Python .venv\Scripts\python.exe. TEMP D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-world.md. Write early. Read TRACKER.md rows R05,R10,R11,R12,R21,R22,R27 first.

You own ONLY:
- game\scripts\pp_overworld\pp_overworld.gml
- game\scripts\pp_map\pp_map.gml
- game\scripts\pp_map_tile\pp_map_tile.gml
- game\scripts\pp_camera\pp_camera.gml
- data\maps\all.json, data\tile_classes_*.json, data\room_palettes.json, data\scene_palettes.json
- data\characters\* (NPC definitions, dealer, Morgan placement)
- data\talk_*.json ONLY where clipboard/bottle lines live (search first)
- tests\test_r2_world_*.py (new)
- knowledge\round2-2026-12-02\REPORT-world.md, and dealer section of ANSWERS.md

Tasks:
R05 Find the dealer NPC. If missing, add one and state in ANSWERS.md where (map, location). Make dealer visually distinct (palette/sprite reference in data). Check existing dealer first before adding.
R10 Backgrounds/map makeover. Keep map sizes identical (do not break anything). Fix things that look out of place: ship broken across the map, weird houses/buildings, noisy tiles. Audit tile classes and palettes, fix the noisy entries. List every change in your report. Visual claims need a screenshot or pixel check script output; do not judge by eye alone.
R11 Zander clips into doors. Fix door collision so he stops before clipping.
R12 Zander/enemy/NPC clip into each other on contact. Add separation so entities do not overlap.
R21 Clipboard obsession: search all dialogue/talk data for clipboard mentions, remove or replace the ones that make no sense. Keep a counted list.
R22 Morgan blocking access to nothing: find Morgan's map placement. Move him or open the path so he does not block a dead end. Note old and new placement.
R27 NPC bottle check and diversity: search NPC inventory data for bottle items. Remove default bottle from NPCs who should not have one. NPC overworld colors should be close to their battle sprites; fix mismatched palettes in data.

Acceptance: run your new tests plus affected tests, paste output. Any map-size change is a failure. Do not edit pp_police or battle files; note cross-lane needs in your report.
