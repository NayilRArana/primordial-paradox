# README verifier pass (second Ember pass), 2026-12-01

FACTS FILE (computed from the tree):

project.json: kill_tiers [1, 3, 6], route_labels ['undecided', 'mercy', 'blooded', 'genocide'], start_map ship_small, base_frame [256, 240], substances_enabled True, corruption weapon_mult [1.0, 1.15, 1.3, 1.5] power_mult [1.0, 1.2, 1.4, 1.7] caps weapon 18 power 24 kirin 30
enemies: 38 rows; 22 pedestrian rows (ped_*); police rows ['police_pcso', 'police_constable', 'police_dog_unit', 'police_armed', 'police_riot', 'police_inspector']; percy mercy_bands [0, 34, 67]; percy hp 40
status effects: 22
substance-flagged items: 8
map ids: ['ship_small', 'ship_cabin', 'southampton_town_quay', 'quay_dock_office', 'drive_m4_corridor', 'wessex_lane_montefiore', 'southampton_high_street', 'wessex_lane_montefiore_court', 'halls_car_park']
game/scripts folders: 33; game/objects: 4; game/rooms: 4
powers: [{"id": "static_jab", "power": 8}, {"id": "tide_step", "power": 6}, {"id": "sky_splitter", "power": 20}, {"id": "sky_splitter_kirin", "power": 22}, {"id": "entropy", "power": 15}, {"id": "gem_quake", "power": 14}]
battle commands text mentions: FIGHT, POWER, TALK, SPARE, ITEM
files that exist: tools/ped_roster.py, tools/police_roster.py, tools/gen_police.py, tools/sfx.py, tools/play_quay_demo.py, tools/play_quay_demo_calm.py, tools/play_quay_ped.py, tools/play_quay_dealer.py, tools/play_encounter_walk.py, tools/osm_to_map.py, tools/make_quay_town.py, tools/make_car_park.py, tools/ped_sprites_gen.py, tools/build_web.py, tools/run_tests.py, docs/AI-BRIDGE.md
tests dir files: 214 test_*.py
Pine run 2026-11-30 numbers (from knowledge notes): 2883 passed, 77 failed; shards 932/26, 1005/42, 946/9

## # Primordial Paradox

1. "Primordial Paradox" UNSUPPORTED
2. "reincarnated Greek gods" UNSUPPORTED
3. "a pipeline that uses Meta's Muse models for writing, vision critique and concept art" UNSUPPORTED
4. "This is the main repository" UNSUPPORTED
5. "A second repository holds only the Meta Global AI Developer Hackathon work" UNSUPPORTED
6. "github.com/NayilRArana/primordial paradox ember" UNSUPPORTED

## ## Meta Global AI Developer Hackathon 2026

1. "This project is an entry to the Meta Global AI Developer Hackathon 2026" UNSUPPORTED
2. "The Muse Ember part started on 2026-11-28" UNSUPPORTED
3. "The project owner stated a 10 USD credit for that work" UNSUPPORTED
4. "That amount is not recorded in this repo" UNSUPPORTED
5. "Earlier Muse Ember edits were made on 2026-11-25 and 2026-11-26" UNSUPPORTED
6. "They covered balance, TALK and dialogue changes" UNSUPPORTED
7. "The backup files were named .bak-20261125-ember and .bak-20261126-ember2" UNSUPPORTED
8. "Those earlier edits are part of the baseline commit" UNSUPPORTED
9. "They are described in knowledge/ember_sweep_2026-11-25/CHANGES.md" OK-CITED
10. "Work from 2026-11-28 onward is in the commits after the baseline" UNSUPPORTED
11. "There is one commit per lane" UNSUPPORTED
12. "Node routing is in knowledge/NODE-ROUTING-2026-11-30.md" OK-CITED

## ## The game

1. "Primordial Paradox is a retro role playing game in the style of the 8-bit NES" UNSUPPORTED
2. "It was built in GameMaker (LTS2026 runtime)" UNSUPPORTED
3. "Greek gods are reincarnated in modern England" UNSUPPORTED
4. "A hurricane batters Southampton's Town Quay" UNSUPPORTED
5. "Percy (Poseidon reborn)" UNSUPPORTED
6. "Captain Morgan are possessed and are causing it" UNSUPPORTED
7. "Zander (Zeus), Konrad (Kronos) and Hadrian (Hades) have to stop them" UNSUPPORTED
8. "The opening is set in "SOUTHAMPTON, ENGLAND. OCTOBER 2027." (`data/intro_text.json`)" OK-CITED
9. "A fight is a bullet-hell dodge plus a conversation" UNSUPPORTED

## ## Controls

1. "These controls come from the project's earlier README, `README-PROJECT.md` in the ember repo." OK-CITED
2. "Use the arrow keys to move." UNSUPPORTED
3. "Press Z to confirm." UNSUPPORTED
4. "Press X to cancel." UNSUPPORTED
5. "Press Enter to start and to send messages in the TALK box." UNSUPPORTED
6. "Hold X to skip the credits." UNSUPPORTED
7. "You can read the intro crawl three times faster by holding Z." OK-CITED

## ## Tools

1 "Python is tooling only" UNSUPPORTED
2 "It covers data gates" UNSUPPORTED
3 "The game itself is GML plus JSON data in `data/`" UNSUPPORTED
4 "The file `tools/sync_data.py` mirrors that data into the game's datafiles folder" CONTRADICTED

## ## Game systems

1. "Tab offers suggestions, repeated lines are refused, an insult shakes the screen, the MERCY bar eases up and shows a number" UNSUPPORTED
2. "An offline keyword judge covers play with no network" UNSUPPORTED
3. "Muse Ember critiqued the offline scoring rules and listed five exploits" UNSUPPORTED
4. "Speed multiplier rises per band and is capped at 1.3" UNSUPPORTED
5. "The effect power rises 1, 2, 3" UNSUPPORTED
6. "His three patterns, Tide Breaker, The Tide Turns and The Whole Sea, each rename themselves per band" UNSUPPORTED
7. "Flash a 30 step telegraph before any strike" UNSUPPORTED
8. "Never keep more than 4 hazards alive" UNSUPPORTED
9. "The owner calling the redone attacks pretty good" UNSUPPORTED
10. "Percy has a variant per tier plus a pleading one for a pacifist" UNSUPPORTED
11. "Every regular enemy has three fear tiers of intro and TALK lines" UNSUPPORTED
12. "The Frightened and Terrified statuses" UNSUPPORTED
13. "The power sky_splitter is locked behind the flag all_encounters_killed" UNSUPPORTED
14. "A Kirin variant plays a lightning dragon effect" UNSUPPORTED
15. "Its two sound cues are built" UNSUPPORTED
16. "Dad's Good Knife is the default weapon" UNSUPPORTED
17. "Master Bolt is owned from kill tier 2 and is the weapon both Sky Splitter powers require" UNSUPPORTED
18. "Static Jab is Zander's own base lightning power and it replaced a borrowed Tide Step" UNSUPPORTED
19. "Tide Step belongs to Percy" UNSUPPORTED
20. "Percy's Flintlock is taken from Percy only on the kill routes" UNSUPPORTED
21. "3 shots, a shrinking ring you stop over a centre ring, a critical on a near perfect overlap" UNSUPPORTED
22. "9 damage against 1 to 6 normally" UNSUPPORTED
23. "An automatic miss if the ring shrinks away" UNSUPPORTED
24. "The first version was a sweeping bar, the ring replaced it on 2026-12-01 and the knife still uses the bar" UNSUPPORTED
25. "Flavour lines mark each tier rise" UNSUPPORTED
26. "pp_save_01.json stays the original file with slots 2 and 3 added, a slot picker on the title, a save written before the credits on the kill route" UNSUPPORTED
27. "Three save stars, quay start, bridge approach, ship deck, that save and heal" UNSUPPORTED
28. "The env var PP_LOAD_SLOT continues a slot automatically for scripted play" UNSUPPORTED
29. "Once all_encounters_killed is set, the quay switches to a calm map and the storm HUD and weather go off" UNSUPPORTED
30. "The Morgan and Percy navy set dressing is removed and pedestrians appear instead of encounters" UNSUPPORTED
31. "Students, a chip shop owner, a pub landlord, a Pompey fan lost in the wrong city, the WI lady and so on" UNSUPPORTED
32. "Each has hp, an attack pattern, an element and a signature status, and reacts with fear by kill tier" UNSUPPORTED
33. "8 pedestrian markers on the map" UNSUPPORTED
34. "A dealer called Bargate Seagull Steve, shop name Quay Side Oddities, sells them" UNSUPPORTED
35. "Renaming several of them away from drug references" UNSUPPORTED
36. "A Gemini review of the dealer copy was attempted and failed" UNSUPPORTED
37. "Kills earn stars, thresholds 1, 2, 4, 7, 10 kills, heat runs 0 to 5, loses one level per 3600 calm steps" UNSUPPORTED
38. "Applies on 5 maps, the quay, the high street and the Wessex Lane and car park maps" UNSUPPORTED
39. "Roaming police patrol, chase, never faster than the hero, and start a fight on touch" UNSUPPORTED
40. "A Detective Inspector boss at heat 5" UNSUPPORTED
41. "8 attack patterns" UNSUPPORTED
42. "It is in the source and was built on 2026-12-01" UNSUPPORTED

## ## Concept art to NES sprite pipeline

1. "Every pedestrian and other newly drawn character goes through the same stages" UNSUPPORTED
2. "tools/ped_sprites_gen.py concepts asks Muse Image, through tools/meta_client.py, for several candidates per character" UNSUPPORTED
3. "It uses a short plain brief" UNSUPPORTED
4. "tools/meta_art.py is the older single asset version" UNSUPPORTED
5. "It also asks SAM 3.1 for a cut" UNSUPPORTED
6. "It writes a silhouette only when the model answer carried a box" UNSUPPORTED
7. "ped_sprites_gen.py build cuts the white background" UNSUPPORTED
8. "It runs a palette first k means in RGB and snaps the result to the NES colours in data/nes_palette.json" UNSUPPORTED
9. "It adds an outline ring and enforces 3 colours per 8x8 tile" UNSUPPORTED
10. "It then writes a strip of three frames, idle0, idle1 and hit, at 64x80 pixels" UNSUPPORTED
11. "tools/quantize_concept.py maps each 16x16 attribute area onto the scene's palette set" UNSUPPORTED
12. "tools/sprite_pipe.py is the earlier general pipeline: segment, downscale, quantise, per tile solver and sheet assembly" UNSUPPORTED
13. "ped_sprites_gen.py judge builds a contact sheet per character" UNSUPPORTED
14. "It asks Muse Ember, vision, to score each candidate, 1, through 10, for readability at small size, silhouette and retro look" UNSUPPORTED
15. "A sample answer is in knowledge/polish_ember_log_sprites.md" UNSUPPORTED
16. "It returned scores and a one line reason per candidate" UNSUPPORTED
17. "ped_sprites_gen.py install copies the best strip into game/sprites_src/enemies/<id>_big.png with a json sidecar" UNSUPPORTED
18. "The validators tools/nes_check.py, tools/palette_synergy.py and tools/nes_audit_all.py are the legality gates" UNSUPPORTED
19. "each has its own 64x80 battle sheet made this way" UNSUPPORTED
20. "an overworld sheet of 30 frames, ped_ow_v1" UNSUPPORTED
21. "Every Muse Image and Muse Ember call made by the generator is appended to knowledge/polish_ember_log_sprites.md" UNSUPPORTED

## ## OpenStreetMap to map pipeline

1. "tools/osm_to_map.py gets OpenStreetMap data once for each place through the Overpass API" OK-CITED
2. "The results are cached under data/osm_cache/" OK-CITED
3. "The script classifies roads, buildings, water, parks, railways and quays" OK-CITED
4. "It draws them onto a 16x16 tile grid at about 8 m per tile" OK-CITED
5. "It simplifies the result to a Final Fantasy style layout" UNSUPPORTED
6. "It writes a Tiled JSON map and a 3x preview PNG in flat placeholder colours" UNSUPPORTED
7. "Three places are configured: Westminster (Big Ben), Winchester High Street and Southampton Town Quay" UNSUPPORTED
8. "The ODbL attribution is written into every output" UNSUPPORTED
9. "Google Maps data is not used" UNSUPPORTED
10. "The shipped levels are then authored, informed by that draft" UNSUPPORTED
11. "tools/make_quay_town.py reads a hand edited layout file (tools/quay_town_layout.txt)" OK-CITED
12. "That file carries osm link lines pointing at OSM door tiles" OK-CITED
13. "The script writes provenance to data/maps/LEVEL-PROVENANCE.json" OK-CITED
14. "The intro car park was rebuilt on 2026-11-29 from specific OSM elements" OK-CITED
15. "These are the surface car park way, the entrance swing gate node, three bollard nodes and a tactile paving node" OK-CITED
16. "All are listed with ids in knowledge/ART-OSM-CARPARK-2026-11-29.md" OK-CITED
17. "tools/make_car_park.py paints it with the existing Wessex court tile sheet" OK-CITED
18. "The downloaded elements are in data/maps/osm/montefiore_parking_2026-11-29.json" OK-CITED
19. "Raw OSM extracts used by the levels are kept in data/maps/osm/" UNSUPPORTED

## ## Node roles

1. "Muse Ember (`muse-ember-1.0`)" : UNSUPPORTED
2. "Dialogue and pattern drafts, enemy and pedestrian copy, vision critique of sprites and screenshots" : UNSUPPORTED
3. "tools/meta_client.py" : OK-CITED
4. "plain text numbered lists (JSON requests failed; its English is stiff, so a person or Claude chooses and edits)" : UNSUPPORTED
5. "Muse Image (`muse-image-1.0`)" : UNSUPPORTED
6. "Concept art for sprites" : UNSUPPORTED
7. "tools/meta_client.py image calls, then our quantiser" : OK-CITED
8. "Gemini" : UNSUPPORTED
9. "An independent second opinion on text and design" : UNSUPPORTED
10. "tools/ai_client.py with PP_AI_BACKEND=gemini" : OK-CITED
11. "it timed out, returned 503 or (on 2026-12-01) a quota error 429 on many attempts, so several lane reviews were never obtained" : UNSUPPORTED
12. "Kaggle" : UNSUPPORTED
13. "GPU notebooks for batch image candidates and segmentation" : UNSUPPORTED
14. "tools/kaggle_r7.py, tools/kaggle/" : OK-CITED
15. "no log I read records a Kaggle run inside the Ember window, so treat its role there as available but unproven" : UNSUPPORTED
16. "Pine (cloud Linux sandbox)" : UNSUPPORTED
17. "The Python test suite, sharded" : OK-CITED
18. "tools/run_tests.py drives it through a pine_offload.py that lives in the author's workspace, not in this repo" : UNSUPPORTED
19. "Claude" : UNSUPPORTED
20. "Coordinator: plans, reviews, integrates and writes what Ember cannot" : UNSUPPORTED
21. "Hermes" : UNSUPPORTED
22. "A set of cheap worker agents the project used earlier; unavailable now (out of credits), so the Claude subagents did that work" : UNSUPPORTED
23. "Draft with Ember first" : UNSUPPORTED
24. "Run tests on Pine, rather than locally" : OK-CITED
25. "Batch art through Muse Image or Kaggle" : UNSUPPORTED
26. "Ask Gemini for a second opinion, with short prompts" : UNSUPPORTED
27. "Log every node call in knowledge/polish_*_log_*.md" : OK-CITED

## ## How it was tested

1. "The suite is under tests/ and is configured by pytest.ini": UNSUPPORTED
2. "It defines four markers windows_only, host_png_bytes, needs_git_checkout, monorepo": UNSUPPORTED
3. "A marker skips a test with a stated reason when the host cannot run it": UNSUPPORTED
4. "Most game tests read the GML source and the JSON data": UNSUPPORTED
5. "The engine cannot be run headless": UNSUPPORTED
6. "Three tests were deselected on Pine test_mix_check_v3 slice run and two test_project freshness tests": UNSUPPORTED
7. "Wall time per shard was about 3 to 4.5 minutes": UNSUPPORTED
8. "The raw results are the files offload-full3-0.json to offload-full3-2.json in the author's Pine results folder not in this repo": UNSUPPORTED
9. "estimated compute cost of about 0.035 USD for the three shards": UNSUPPORTED
10. "a separate model cost field of about 0.41 USD": UNSUPPORTED
11. "tools/check_data.py": CONTRADICTED
12. "It runs schema, range and reference checks over every data file": UNSUPPORTED
13. "It also simulates every bullet pattern with the engine's own rules the 900 step cap, the 24 pixel spawn exclusion, the declared hazard count": UNSUPPORTED
14. "check_data: all files pass": OK-CITED
15. "The real game window is driven with key presses and screenshots": UNSUPPORTED
16. "tools/play_quay_demo.py title, Continue slot 1, FIGHT a rat to the kill": UNSUPPORTED
17. "tools/play_quay_demo_calm.py loads a seeded save through PP_LOAD_SLOT and shows the calm quay with pedestrians and police": UNSUPPORTED
18. "tools/play_quay_ped.py walk to a pedestrian and fight it": UNSUPPORTED
19. "tools/play_quay_dealer.py talk to the dealer, open the shop": UNSUPPORTED
20. "These need Windows, a built game and the idle gate": UNSUPPORTED
21. "I did not re-run them for this README": UNSUPPORTED
22. "the police spawn code read map.width when the real field is map.w": OK-CITED
23. "This crashed on the first kill on the quay": OK-CITED
24. "play_quay_demo.py found it": OK-CITED
25. "The six once only side fights never started because they were battle triggers that fire only on CONFIRM": OK-CITED
26. "play_encounter_walk.py found them": OK-CITED
27. "They were fixed by making them walkable markers knowledge/ENCOUNTERS-PROGRESS-2026-11-28.md": OK-CITED
28. "A user report that Percy was missing from the party after Continue was traced to a save never being written before the credits": OK-CITED
29. "A headless roster simulation checked that fix, not scripted play": UNSUPPORTED
30. "Muse Ember vision also flagged HUD clipping and an unaffordable shop in screenshots knowledge/polish_ember_log_playtest2.md": OK-CITED
31. "Those findings were not triaged": UNSUPPORTED

## ## Known failing tests and unverified areas

1. "Honest status as of 2026-12-01" UNSUPPORTED
2. "test_bake_meta 7, test_demo_overlay 9, test_event_audio_map 6, test_project 5, test_scene_palette_set 4, test_demo_cut_180 3, test_final_battle 3, test_map_style 3, test_models_used 3, test_music_coverage 3, test_music_everywhere 3" UNSUPPORTED
3. "one or two each in test_cleanroom, test_fight_endings, test_judge_frames, test_ship_interior, test_talk_live_s5 and 18 other files" UNSUPPORTED
4. "weapon sprite tests in test_final_battle, test_demo_overlay, test_scene_palette_set, test_scene_palettes" are pre existing OK-CITED
5. "test_wessex_court" generators_current test and script "tools/wire_s1_approach.py" would overwrite the dialogue rewrite and is slated for retirement OK-CITED
6. "tools/wire_s1_approach.py" exists CONTRADICTED
7. "test_map_style, test_event_audio_map, test_storm_wind" are pre existing or unrelated OK-CITED
8. "enemy_phases director name check" is pre existing or unrelated OK-CITED
9. "a build inputs test that wants two Kirin sound files (kirin_gather.wav and kirin_strike.wav under the sfx audio folder) that have not been generated" OK-CITED
10. "test_bake_meta fails because the baked Meta answers lack rows for newly added reachable cards" UNSUPPORTED
11. "It needs a live key bake" UNSUPPORTED
12. "The remaining failures were not individually triaged" UNSUPPORTED
13. "many are gaps of the slim upload (no audio, caches or generated mirrors)" OK-CITED
14. "most of the newest systems are in a build" OK-CITED
15. "They have not been played through by the project owner" OK-CITED
16. "Picker and save stars" are unverified OK-CITED
17. "Result box paging" is unverified OK-CITED
18. "Sound effects" are unverified OK-CITED
19. "Sky Splitter unlock" is unverified OK-CITED
20. "Ring gun" is unverified OK-CITED
21. "Police heat" is unverified OK-CITED
22. "Calm quay" is unverified OK-CITED
23. "Gemini reviews for the calm world, police and several other lanes were not obtained" UNSUPPORTED
24. "Full local suite re-runs after the last lanes are not recorded" UNSUPPORTED
25. "Konrad post boss unlock flag" is an open design item UNSUPPORTED
26. "Percy still dropping Tide Step as a reward" is an open design item UNSUPPORTED
27. "a fourth party slot" is an open design item UNSUPPORTED
28. "wiring the remaining Percy sound effects" is an open design item UNSUPPORTED

## ## Build and run

1. "Windows only." UNSUPPORTED
2. "You need GameMaker LTS2026 installed and signed in once." UNSUPPORTED
3. "The author uses runtime 2026.0.0.23." OK-CITED
4. "Command line builds need the IDE's licence." OK-CITED
5. "python -m venv .venv" UNSUPPORTED
6. ".venv\Scripts\python -m pip install -r tools\requirements.txt" CONTRADICTED
7. "python tools/check_data.py" CONTRADICTED
8. "powershell -NoProfile -ExecutionPolicy Bypass -File tools/run.ps1" CONTRADICTED
9. "tools/run.ps1 checks the data, regenerates the project files, and builds with Igor. It then launches the game." CONTRADICTED
10. "-Compile builds only" CONTRADICTED
11. "-SkipChecks skips the Python gates" CONTRADICTED
12. "-NoBridge does not start the TALK bridge" CONTRADICTED
13. "Exit codes are 0 built, 1 a check failed, 2 GameMaker or the licence is missing, and 3 Igor failed." UNSUPPORTED
14. "A WebAssembly build is tools/build_web.py." UNSUPPORTED
15. "Offline play needs no key." UNSUPPORTED
16. "Set PP_AI_BACKEND=mock for the tooling." UNSUPPORTED
17. "Set PP_AI_MODE=replay so TALK serves recorded answers from data/ai_cache." UNSUPPORTED
18. "Live calls read keys from environment variables. Use MODEL_API_KEY or META_API_KEY for Meta, and GEMINI_API_KEY for Gemini." UNSUPPORTED
19. "Never put a key in a file." UNSUPPORTED
20. "Regenerate generated data with the lane scripts." UNSUPPORTED
21. "run python tools/gen_percy_patterns.py" CONTRADICTED
22. "run python tools/sync_data.py" CONTRADICTED
23. "Run python -m pytest tests -q for the suite." UNSUPPORTED
24. "run python tools/run_tests.py to use Pine" UNSUPPORTED

## ## Layout

1. "PrimordialParadox.yyp": OK-CITED
2. "GameMaker project": OK-CITED
3. "3 rooms": CONTRADICTED
4. "a datafiles folder that is generated from data/": UNSUPPORTED
5. "encounters": UNSUPPORTED
6. "dialogue": UNSUPPORTED
7. "patterns": UNSUPPORTED
8. "flags": UNSUPPORTED
9. "credits": UNSUPPORTED
10. "recorded AI answers": UNSUPPORTED
11. "validators": UNSUPPORTED
12. "named above": OK-CITED
13. "knowledge/": UNSUPPORTED
14. "design notes": UNSUPPORTED
15. "audits": UNSUPPORTED
16. "per lane Muse Ember logs polish_ember_log_*.md": OK-CITED
17. "specs/": UNSUPPORTED
18. "specifications": UNSUPPORTED
19. "the longer write ups": UNSUPPORTED
20. "output/ and build/ are generated": UNSUPPORTED
21. "not in git": UNSUPPORTED

## ## Credits and licences

1. "(c) 2026 Nayil Arana" UNSUPPORTED
2. "(see LICENCE)" UNSUPPORTED
3. "Made for the Meta Global AI Developer Hackathon 2026" UNSUPPORTED
4. "Press Start 2P" UNSUPPORTED
5. "SIL Open Font Licence 1.1" UNSUPPORTED
6. "knowledge/licences/" UNSUPPORTED
7. "map data (c) OpenStreetMap contributors" UNSUPPORTED
8. "ODbL 1.0" UNSUPPORTED
9. "GameMaker LTS2026 by YoYo Games" UNSUPPORTED
10. "The in game credits roll lives in data/credits.json" UNSUPPORTED

## ## Generated gate results (main repo only)

1. "Generated gate results (main repo only)" UNSUPPORTED
2. "The block below is written by `python tools/readme_badges.py --write`" CONTRADICTED
3. "It is verified by `--verify`" CONTRADICTED
4. "It was generated on an earlier tree" UNSUPPORTED
5. "It can lag behind the text above" UNSUPPORTED
6. "Re-run the tool to refresh it" UNSUPPORTED
7. "readme-author: muse-ember-1.0" UNSUPPORTED
8. "body-sha256: 9a80da061d3c303de4bad7b6d17c2d7d0eade5f5e22859ac0700dcefe0f6209e" UNSUPPORTED
