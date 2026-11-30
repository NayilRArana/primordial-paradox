# DEMO-SCRIPT (draft by Muse Ember, verified by a second Ember pass against a facts file; a person checks before use)

# Primordial Paradox judge demo script, 3 minutes

Prerequisites to state before starting: Windows only, built game, idle gate on. Seeded save is slot 2, loaded with PP_LOAD_SLOT=2. Python is tooling only.

| Time | What is on screen | What to say | Which tool or key drives it |
|---|---|---|---|
| 0:00 to 0:20 | Title and intro text: SOUTHAMPTON, ENGLAND. OCTOBER 2027. TEN PAST FOUR. RAIN, OBVIOUSLY. | "This is Primordial Paradox, a NES style RPG at 256 by 240 in GameMaker LTS2026. A hurricane batters Southampton Town Quay. Percy and Captain Morgan are possessed. Zander, Konrad and Hadrian must stop them." | Built game in Windows |
| 0:20 to 0:45 | Rat fight at the quay, bullet dodge plus conversation. Commands visible: FIGHT, POWER, TALK, SPARE, ITEM. | "Fights are bullet dodge plus conversation. TALK is typed text judged for kindness and hostility, filling a MERCY meter, then SPARE. Or take HP to zero, which is a kill, recorded, and changes the route. Kill tiers are at 1, 3 and 6 kills." | tools/play_quay_demo.py |
| 0:45 to 1:05 | MERCY meter in the rat fight (Percy is not in this scripted run). | "The MERCY meter rises as you talk. Later, Percy has three mercy bands at 0, 34 and 67 percent (not shown in this rat fight). As kills rise, regular enemies show fear." | tools/play_quay_demo.py |
| 1:05 to 1:30 | Seeded slot 2 loaded, quay shown as a calm map. | "Now the seeded slot 2 save, loaded with PP_LOAD_SLOT=2. After all kills and Percy dead, the quay becomes a calm map with 22 pedestrian types instead of encounters. Sky Splitter unlock needs every counted encounter with a kill flag and nobody spared." | tools/play_quay_demo_calm.py, PP_LOAD_SLOT=2 |
| 1:30 to 1:50 | Pedestrians on the calm quay. | "This calm quay replaces encounters with pedestrians. Police heat is separate, with stars from kills and six police types." | tools/play_quay_ped.py, PP_LOAD_SLOT=2 |
| 1:50 to 2:10 | Dealer stall: Quay Side Oddities. | "The dealer is Quay Side Oddities, with comic fictional items. The switch is substances_enabled is true." | tools/play_quay_dealer.py, PP_LOAD_SLOT=2 |
| 2:10 to 2:35 | Save slots and pipeline tools on screen, brief cutaway. | "There are three save slots. The pipeline is Muse Image concept art, into our NES palette quantiser at 3 colours per 8 by 8 tile, then Ember vision scoring, then nes_check, palette_synergy and nes_audit_all gates. OpenStreetMap data drives the quay layout." | check_data, qa_gate.py, runtime reference model tests |
| 2:35 to 3:00 | Ember usage trace file open on screen. Spoken line in next column is required. | "On Muse Ember usage: 2594 logged calls since 2026-11-28, about 1.11 USD at list price against a 10 USD cap. The trace is in knowledge/EMBER-USAGE-TRACE.md. Remaining balance must be read from the Meta dashboard. Ember is not used by the shipped game at run time." | knowledge/EMBER-USAGE-TRACE.md |

## Say out loud

Say out loud: TALK judging here is replayed from a cache in data/ai_cache, with PP_AI_MODE=replay, so the game plays offline. Live judging uses Meta muse-spark-1.3 via tools/ai_bridge.py, and an offline keyword judge also exists.

Say out loud: The last full test run on Pine had 2883 passed and 77 failed, and the play_demo check fails.

Say out loud: The newest systems, save stars, sky splitter unlock, ring gun, police heat and calm quay, are in a build but have not been played through by the owner. Gemini reviews were mostly not obtained.

## Verifier notes (second Ember pass; unsupported or overclaiming sentences)

NONE
