# PRESS-KIT (draft by Muse Ember, verified by a second Ember pass against a facts file; a person checks before use)

# Primordial Paradox

## Headline pitch

Primordial Paradox is a NES style RPG set in Southampton in October 2027, where a hurricane batters Town Quay and the possessed Percy and Captain Morgan must be stopped by Zander, Konrad and Hadrian. It pairs bullet dodge combat with typed conversation, mercy and a recorded kill count that changes the route and the town itself.

## Features

- Five commands in every fight: FIGHT, POWER, TALK, SPARE and ITEM. TALK is typed text judged for kindness and hostility, which fills a MERCY meter before SPARE becomes the answer.
- Or reduce HP to zero. A kill is recorded, with tiers at 1, 3 and 6 kills, and route labels currently undecided, mercy, blooded and genocide.
- Percy has three mercy bands at 0, 34 and 67 percent, with a speed multiplier of up to 1.3 and three patterns.
- As kills rise, regular enemies show fear through Frightened and Terrified statuses. There are 22 status effects in total.
- Police heat uses stars from kills and six police types. Sky Splitter is unlocked when every counted encounter has a kill flag and nobody was spared.
- After all kills and Percy dead, the quay becomes a calm map with 22 pedestrian types instead of encounters. Three save slots are supported, and Quay Side Oddities sells comic fictional items when substances_enabled is true.

## How it was built

The game is built in GameMaker LTS2026 for Windows at 256x240, with Python used for tooling only. OpenStreetMap data drives the quay map layout. The art pipeline runs from Muse Image concept art, through a custom NES palette quantiser using 3 colours per 8x8 tile and the NES palette, to Ember vision scoring, then install and legality gates named nes_check, palette_synergy and nes_audit_all. Validation uses check_data for schemas and bullet simulation, about 2,700 pytest tests, runtime reference model tests for the calm unlock and save flags, and qa_gate.py. Tools include play_quay_demo.py for a rat fight at the quay and play_quay_demo_calm.py, play_quay_ped.py and play_quay_dealer.py for the seeded slot 2 save loaded by PP_LOAD_SLOT=2.

## Node roles

- **muse-spark-1.3**: live TALK judging via tools/ai_bridge.py, with recorded answers in data/ai_cache for offline replay through PP_AI_MODE=replay. An offline keyword judge also exists.
- **Muse Ember (muse-ember-1.0)**: dialogue drafts and judged selection with human review, pedestrian and police copy, sprite and screenshot vision critique, boss pattern tables checked by the data validator simulation, the shared scoring CLI tools/ember_score.py, and README prose through tools/readme_meta.py. Ember is not used by the shipped game at run time.
- **Muse Image 1.0**: concept art. **SAM 3.1**: cut silhouettes.
- Ember usage since 2026-11-28 is 2,594 logged calls, about 1.11 USD at list price against a 10 USD cap. The trace is in knowledge/EMBER-USAGE-TRACE.md. Any remaining balance must be read from the Meta dashboard.

## Truthful limits

- The last full test run on Pine had 2,883 passed and 77 failed, and the play_demo check fails.
- The newest systems, save stars, sky splitter unlock, ring gun, police heat and calm quay, are in a build but have not been played through by the owner.
- Gemini reviews were mostly not obtained.
- TALK answers are replayed from a cache when the game is played offline.

## Verifier notes (second Ember pass; unsupported or overclaiming sentences)

NONE
