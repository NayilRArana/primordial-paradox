Status: done with honest limits. No em or en dashes used.

## What changed per file

1. knowledge/round2-2026-12-02/REPORT-r4-maps.md: this report.
2. knowledge/round2-2026-12-02/contact-r10.png: 6 labelled map panels. Built by knowledge/round2-2026-12-02/make_contact_r10.py.
3. knowledge/round2-2026-12-02/r10-frames/: render_map_shot whole frames for wessex_lane_montefiore, southampton_high_street, wessex_lane_montefiore_court, halls_car_park.
4. knowledge/round2-2026-12-02/render_r10.py and make_contact_r10.py: render and contact builders.
No game, data, test or tool file was edited.

## R19 truth check (from code, file and line)

The TRACKER R19 note and the round 3 commit message (bb930ef, chance drops) match the code.
- Field: drops, in data/enemies/all.json, 38 occurrences (grep count), one per enemy, each a list of chance rows with real item ids.
- GML: pp_battle_roll_drop in game/scripts/pp_battle_director/pp_battle_director.gml:1850. It returns undefined when the enemy has no drops array, rolls one chance per drop row on the fight seeded stream, grants into the actor bag, points the ledger bag at it (pp_battle_director.gml:1881), and logs PP: drop granted at pp_battle_director.gml:1882.
- Call site: pp_battle_director.gml:1921, inside the kill block, after the fixed rewards which are untouched.
- Banner: * FOUND A <item>. IT IS IN THE BAG. at pp_battle_director.gml:1728, on the closing board.
- Tests: tests/test_r3_combat.py covers the roll, the clamp, and the banner. R19 is DONE and the claim in the commit message is true.

## R10 truth check (from code)

Round 3 did these, and they are in the code:
- Quay row 0 tree cycle fix and halls car park strip to wall A, B, B, A with collision 1: pinned by tests/test_r3_world.py::test_quay_top_edge_no_longer_draws_blocked_floor and tests/test_r4_fix.py (car park generator paints the west gate strip to match).
- Two new battle backgrounds: data/encounters/all.json:9 names bg_battle_deck_night_r3 and data/encounters/all.json:145 and 177 name bg_battle_quay_dusk_r3.
Round 3 did NOT do a frame by frame visual judgment of every map. That is what this lane did, with the limits below.

## Frame by frame judgment (data renders, not in-game screenshots)

Method: tools/render_map_shot.py --whole for the four maps its SETS cover (wessex_lane_montefiore, southampton_high_street, wessex_lane_montefiore_court, halls_car_park), plus the committed output previews for southampton_town_quay (output/quay_block_preview.png) and drive_m4_corridor (output/drive_corridor_preview.png). Judged by the orchestrator with vision on contact-r10.png. The game was NOT launched in this lane, so every map below is NOT PLAYED in game. ship_small, ship_cabin, quay_dock_office and drive_m4_corridor cannot be rendered by render_map_shot.py (KeyError ship_interior_tiles, the tool only covers three tilesets), and ship_small, ship_cabin and quay_dock_office have no committed preview, so those three are NOT PLAYED and NOT RENDERED. Their data level checks (map sizes unchanged, quay blocked floor empty) pass in tests/test_r3_world.py.

Per map verdict from contact-r10.png:
- southampton_town_quay: WARNING. Building is a flat brick facade with no roof, windows and doors on brick. Cobble quay and water bands are open, no blocked floor, no NPC clipping seen. No ship in the water, so ship broken cannot be judged here. Ship maps are separate (ship_small, ship_cabin).
- drive_m4_corridor: FAIL as rendered. The committed preview shows a black void over the top part, a thin grass strip, and a bottom field of dense white and grey blobs that does not read as a motorway. Two sprites stand on the grass, one about three times the other. This may be a preview tool slice rather than the real map, and it needs a real in-game look before anyone calls it fixed or broken.
- wessex_lane_montefiore: FAIL as a map frame. It reads as one door, two barred windows and a wood floor, an interior close up, not a location. No NPC clipping, no ship.
- southampton_high_street: WARNING. Road and pavements are clear and continuous. Both sides are four identical repeated brick units with identical windows and doors, no variation, no roofs, no NPCs or cars. Houses read as texture.
- wessex_lane_montefiore_court: PASS with warnings. Most coherent outdoor map. Tree border, cross paths, grass rectangles and bottom road are open. Top building block is cropped at the map edge and windows are tiny and repetitive. No clipping seen.
- halls_car_park: PASS. Cleanest panel. Eight cars correctly in bays, drive aisle clear, building and grass read correctly. No NPC clipping.
- ship_small, ship_cabin, quay_dock_office: NOT PLAYED, NOT RENDERED. No evidence either way from this lane. The REQUEST line about the ship broken on the map and houses weird is therefore still open for these three.

## Exact check

Commands from the repo root:

    .venv/Scripts/python.exe knowledge/round2-2026-12-02/render_r10.py
    .venv/Scripts/python.exe knowledge/round2-2026-12-02/make_contact_r10.py

Pasted output (render_r10.py, tail):

    wessex_lane_montefiore 0 render_map_shot: wessex_lane_montefiore 256x240 at camera [0, 0]
    southampton_high_street 0 render_map_shot: southampton_high_street 256x480 at camera [0, 0]
    wessex_lane_montefiore_court 0 render_map_shot: wessex_lane_montefiore_court 512x384 at camera [0, 0]
    halls_car_park 0 render_map_shot: halls_car_park 512x384 at camera [0, 0]
    wrote .../contact-r10.png (1144, 1276)

The other five maps returned returncode 1 with KeyError ship_interior_tiles and similar tileset gaps in tools/render_map_shot.py SETS.

## Result

R19 verified true from code. R10 judged frame by frame on data renders: 2 PASS, 2 WARNING, 2 FAIL as rendered, 3 NOT PLAYED. R10 stays PARTIAL. The houses weird complaint is confirmed on quay and high street (flat repeated facades). The ship broken complaint cannot be judged from renders because the ship interior maps cannot be rendered by the tool and no ship is visible in any panel. A real in-game playtest pass is still needed for all nine maps, especially drive_m4_corridor and the three ship and office maps.
