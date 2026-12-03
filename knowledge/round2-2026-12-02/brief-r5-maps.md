# Lane r5-maps brief. Repo is the cwd: D:\AI Agent Automations\Shared\projects\primordial-paradox. Work only there. No em or en dashes anywhere. Never reset, checkout, stash or clean git. No credentials, no commits. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r5-maps.md. Write it early.

Goal: close R10 with a real in-game frame by frame pass over every map. Round 4 judged data renders only and left ship_small, ship_cabin and quay_dock_office NOT PLAYED and NOT RENDERED, and drive_m4_corridor FAIL as rendered. This lane launches the built game on a COPY of the saves, screenshots every one of the 9 maps in data\maps\all.json in game, and judges each screenshot with vision.

You own ONLY these paths:
- tools\play_r5_maps.py (new driver; build on tools\play_r2_all.py Session and phases, do not edit play_r2_all.py)
- knowledge\round2-2026-12-02\REPORT-r5-maps.md
- knowledge\round2-2026-12-02\contact-r5-maps.png
- knowledge\round2-2026-12-02\r5-frames\ (new directory, screenshots only)

Context to read first: knowledge\round2-2026-12-02\REPORT-r4-maps.md, knowledge\round2-2026-12-02\TRACKER.md row R10 (orig REQUEST line in knowledge\round2-2026-12-02\REQUEST.md), tools\play_r2_all.py (Session, restore_saves, PP_WARP and PP_WARP_SHOTS usage, phaseH ship_small warp, phaseB quay warp), tools\pp_launch.py (idle gate policy; if the gate refuses a launch, record the exact refusal and report NOT PLAYED, do not use --force), data\maps\all.json (9 map ids: ship_small, ship_cabin, southampton_town_quay, quay_dock_office, drive_m4_corridor, wessex_lane_montefiore, southampton_high_street, wessex_lane_montefiore_court, halls_car_park).

Save safety (hard rules):
- restore_saves() from play_r2_all is the pattern: backup is D:\Temp\pp-tmp\r3-saves-backup (pp_save_01..03.json already present), restore before every phase and in a finally block, and print sha256 of the slots before and after to prove Nayil saves were not destroyed. Never launch without the restore.
- Close the game after every phase (Session.finish does this). At the end, confirm no PrimordialParadox process is left running and say so in the report.
- Do not run any make_ship_interior, make_style_b_places, make_quay_town or wire_s1_approach tool.

Tasks:
1. Driver: one phase per map. Warp into each map in game. Start with the pattern that works per map and record which you used: PP_WARP "<map>:start" (phaseB pattern), PP_WARP "<map>" (phaseH pattern), or loading slot 1 plus PP_WARP_SHOTS to a walkable tile. If a map has no start or no warp path, say so with the GML or data evidence and use a door path if the data shows one. For drive_m4_corridor (160x24), capture at least two camera positions (west and east ends). For ship_small, ship_cabin and quay_dock_office, a real in-game screenshot is the whole point of this lane: get one or report exactly why the warp cannot reach it.
2. In each map: screenshot on arrival, walk a short leg in two directions, screenshot again. Judge each screenshot with vision (you can see images you open): ship broken across the map or not, houses and buildings weird or not, noisy tiles, blocked floor, door clipping, NPC colours, Percy visible on the quay (24 tall now) and how he reads. Copy every frame into knowledge\round2-2026-12-02\r5-frames\ and build contact-r5-maps.png with one labelled frame per map (9 frames, plus a second drive corridor frame if you took one).
3. Also capture the two new battle backgrounds in game if a driver reaches them (bg_battle_deck_night_r3 and bg_battle_quay_dusk_r3, named in data\encounters\all.json). If no driver reaches them cheaply, say NOT PLAYED for those two and move on; do not spend the whole lane on them.
4. If the game cannot be launched from your shell, say so plainly in the report with the command and the output, mark every map NOT PLAYED, and do not build contact-r5-maps.png from data renders pretending they are in-game shots. Never claim a screenshot you did not see.
5. End the report with: what changed per file, exact checks run with pasted output, per map verdict list, and whether the game process is closed.

Acceptance: REPORT-r5-maps.md exists with a per map in-game verdict for all 9 maps or a plain NOT PLAYED statement with the launch output, r5-frames holds the real screenshots, contact-r5-maps.png exists if the game launched, save hashes prove the slots were restored, and no game process is left running.
