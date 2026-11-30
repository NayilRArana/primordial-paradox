# README fact check log (2026-12-01)

Each README section was sent with excerpts of the ground truth files and the checker was asked to list unsupported or contradicted claims. Gemini via tools/ai_client.py (PP_AI_BACKEND=gemini, retry on 503), Muse Ember via tools/meta_client.py (plain text). Keys are never printed.

## game checked by ember (2026-11-30 13:13)

Answer:
1. The claim that the game is a retro role playing game in the style of the 8 bit NES is not supported by the facts.
2. The claim that it was built in GameMaker LTS2026 runtime is not supported by the facts.
3. The claim that the opening text is in data/intro_text.json is not supported. The facts only attribute the text SOUTHAMPTON, ENGLAND. OCTOBER 2027. to the last line in STATE.md.
4. The claim that a fight is a bullet hell dodge plus a conversation is not supported by the facts.
5. The description of the MERCY meter as a measure of forgiveness and the claim that kills change the rest of the game are not supported. The facts only state TALK to fill MERCY then SPARE, or take HP to zero, and list kill tiers and route labels.
6. The claim that Python covers data gates, art and music pipelines, the test suite and the build scripts, and that JSON data in data/ is mirrored into the datafiles folder by tools/sync_data.py, is not supported. The facts only state that game scripts are GML and tools are Python.

## systems_a checked by gemini (2026-11-30 13:15)

Answer:
ERROR after 4 attempts: gemini answered 429 after 3 attempt(s): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing deta

## systems_b checked by gemini (2026-11-30 13:17)

Answer:
ERROR after 4 attempts: gemini answered 429 after 3 attempt(s): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing deta

## testing checked by gemini (2026-11-30 13:20)

Answer:
ERROR after 4 attempts: gemini answered 429 after 3 attempt(s): {   "error": {     "code": 429,     "message": "You exceeded your current quota, please check your plan and billing deta

## Note on routing (2026-12-01)

The pipelines and nodes sections above were first sent through tools/meta_client.py in the same process that had set PP_AI_BACKEND=gemini for the Gemini calls, so they went to Gemini and failed with the same quota error (429). Those two failed entries were removed and the sections were re-asked in a fresh process with Muse Ember only; the Gemini quota error for systems_a, systems_b and testing is kept above as the honest result: Gemini could not check them (daily quota exhausted), so Muse Ember checked those sections instead, below.

## systems_a checked by ember (2026-11-30 13:21)

Answer:
1. The battle command list FIGHT POWER TALK SPARE ITEM and the live path through tools/ai_bridge.py are not in the FACTS.
2. The Ember critique file is named knowledge/polish_ember_log_mercy2.md in the FACTS not knowledge/polish_ember_log_mercy.md and the five listed exploits are not in the FACTS.
3. The claim that Percy patterns flash a 30 step telegraph before any strike and that the notes call the attacks pretty good are not in the FACTS.
4. The claim that the kill tier is read by dialogue Percy's variants the corruption table and the heat system and that Percy has a pleading pacifist variant are not in the FACTS.
5. The definition of all_encounters_killed in terms of every counted encounter having a kill flag and nothing spared plus the lightning dragon effect and the two sound cues built by tools/sfx.py are not in the FACTS.
6. The equipment menu claim about own_flag and equip_flag Dad's Good Knife as default weapon Master Bolt being required by both Sky Splitter powers and Static Jab replacing a borrowed Tide Step are not in the FACTS.

## systems_b checked by ember (2026-11-30 13:21)

Answer:
1. Flintlock automatic miss if the ring shrinks away is not in the FACTS, and neither is the first version sweeping bar replaced on 2026-12-01 with the knife still using the bar.
2. Corruption flavour lines marking each tier rise are not in the FACTS.
3. Save slot picker on the title and save stars that save and heal are not in the FACTS.
4. Calm world storm HUD and weather switching off, removal of Morgan and Percy navy set dressing, pedestrians appearing instead of encounters, and the Percy route being left untouched are not in the FACTS.
5. Pedestrian list of students, chip shop owner, pub landlord, Pompey fan and WI lady, and each pedestrian having hp, an attack pattern, an element and a signature status and reacting with fear by kill tier are not in the FACTS.
6. Dealer shop name Quay Side Oddities, the named heat maps, roaming police patrolling and starting a fight on touch, and heat running 0 to 5 are not in the FACTS.

## pipelines checked by ember (2026-11-30 13:21)

Answer:
1. The text describes tools/meta_client.py and tools/meta_art.py asking Muse Image and SAM 3.1 for a cut and writing a silhouette only when the model answer carried a box. The facts do not mention these scripts, SAM 3.1, or silhouette behaviour.
2. The text describes tools/quantize_concept.py as a scene level counterpart mapping each 16x16 attribute area onto a scene palette set because that is the only mapping a NES picture chip can draw. The facts do not mention this script or this mapping claim.
3. The text describes tools/sprite_pipe.py as an earlier general pipeline with segment, downscale, quantise, per tile solver and sheet assembly. The facts do not mention this script or these stages.
4. The text names tools/nes_check.py, tools/palette_synergy.py and tools/nes_audit_all.py as legality gates for install. The facts do not mention these validators or their role.
5. The text claims 22 pedestrian types from tools/ped_roster.py and a 30 frame overworld sheet named ped_ow_v1 for each type. The facts do not mention the count, this roster script, or any overworld sheet.
6. The text says the car park rebuild used a tactile paving node. The facts say the source had a lowered kerb node, with no tactile paving node listed.

## nodes checked by ember (2026-11-30 13:21)

Answer:
1. Ember enemy and pedestrian copy and screenshot critique are not listed in the facts, which mention dialogue, pattern drafts, room critique and talk judging.
2. Gemini returning 503 on many attempts and several lane reviews never obtained are not supported, the facts say it timed out twice on large prompts.
3. The claim that no log records a Kaggle run inside the Ember window is not in the facts, which only say Kaggle is installed and patterns exist.
4. The claim that tools/run_tests.py drives Pine is not in the facts, which give a different pine_offload.py path and command.
5. Hermes as a set of cheap worker agents used earlier is not supported, the facts only say Hermes is out of OpenCode credits.
6. Running tests on Pine rather than locally is stated without the facts exception for GML or Windows only changes.

## testing checked by ember (2026-11-30 13:21)

Answer:
1. The text claims the Pine result files record a small compute cost and a separate model cost, but the Facts mention no costs.
2. The text claims tools/check_data.py passed with all files pass, but the Facts do not mention tools/check_data.py or any pass result.
3. The text describes tools/play_quay_demo_calm.py, tools/play_quay_ped.py and tools/play_quay_dealer.py and their Windows and idle gate requirements, but the Facts support only play_quay_demo.py and play_encounter_walk.py.
4. The text claims Muse Ember vision flagged HUD clipping and an unaffordable shop in knowledge/polish_ember_log_playtest2.md, but the Facts do not mention that log or those findings.
5. The text claims test_bake_meta fails because baked Meta answers lack rows for newly added reachable cards and needs a live key bake, but the Facts give no reason for test_bake_meta failures.
6. The text claims one or two failures each in test_cleanroom, test_fight_endings, test_judge_frames, test_ship_interior and test_talk_live_s5 and in 22 other files, but the Facts list only the eleven files with counts totalling 49 and do not support those additional files.

## Verdict on the checks (Claude, 2026-12-01)

Gemini could not check any section (429 quota on every attempt). Muse Ember checked six sections but only against short excerpts, so most of its points were "not in the facts" rather than contradictions. What changed because of them: the "22 other files" failing-test count was wrong and is now 18 (34 files fail in total; recounted from the Pine result files); the Gemini sentence now names quota errors as well as timeouts and 503; the Pine cost sentence now gives the recorded figures. Points checked by hand and kept: the Ember critique file name (mercy log, not mercy2), the tactile paving node (named in ART-OSM-CARPARK-2026-11-29.md), the run_tests.py to Pine link (its own docstring).
