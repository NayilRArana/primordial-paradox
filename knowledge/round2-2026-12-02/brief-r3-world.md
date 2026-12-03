# Lane r3-world brief. Repo is the cwd. Work only there.

Rules: No em or en dashes anywhere in code, data, comments or reports. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-world.md. Write it early and update it. Read knowledge\round2-2026-12-02\TRACKER.md rows R10, R22, R27 first.

You own ONLY these paths (no other lane touches them):
- game\scripts\pp_overworld\pp_overworld.gml
- data\maps\all.json
- data\characters\ (any files there)
- tests\test_r3_world.py (new file)
- knowledge\round2-2026-12-02\REPORT-r3-world.md
If a fix needs a file outside this list, do NOT edit it. Note it in your report for the orchestrator. NEVER run tools\make_ship_interior.py, make_style_b_places.py, make_quay_town.py or wire_s1_approach.py.

Tasks:
R27 Diverse NPCs whose colours match their battle sprite. Current state: the overworld pedestrian look pick is random, so it cannot match. Change pp_overworld.gml so each NPC actor gets a DETERMINISTIC look keyed to its id or encounter, and where an actor maps to a battle sprite, the look palette is the closest pedestrian frame to that battle sprite palette (use data\palettes\ or data\palette.json and the battle sprite files under game\datafiles\art\ as reference; measure dominant colours with a small script file if needed). Dealer must stay distinguishable. Add tests in tests\test_r3_world.py that the pick is deterministic (same actor, same look, twice) and that the dealer look differs from the common pedestrian looks.
R22 Fix Morgan blocking nothing. You have authority to move him. Current: morgan actor in data\maps\all.json around (6,9), audit says he blocks no door or path; the real gate is the storm wind gate at (23,32). Move Morgan so his placement is meaningful: put him ON the path the player must cross to reach that gate, or at the gate itself, so blocking reads as intentional, and update any position pins in data\maps\all.json that reference his old spot. Keep his encounter, dialogue and flags identical. Add a test that his new tile is on a walkable path tile and adjacent to or on the route to the gate.
R10 Map and background makeover, data side. Do a visual audit list first in your report: use tools\check_maps.py and look at data\maps\all.json for the broken ship across the map and weird houses (tile classes, room_palettes). Fix what is fixable in your owned files without changing any map SIZE (sizes must stay identical or tests break): fix tile class or palette entries that render out of place, keep collision identical. List every fix with before and after values. Do not touch battle background png files (the art lane owns those).

Acceptance: tests\test_r3_world.py passes, plus tests\test_r2_round2.py still passes. Map sizes unchanged: prove it in the report with a before/after size dump from a script file. A claim without command output counts as not done. End your report with: what changed, per file; the exact check you ran; the result.
