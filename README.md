# Primordial Paradox

A retro NES style role playing game. It is about reincarnated Greek gods on Southampton's Town Quay.

You win fights by talking as well as by hitting.

It is a GameMaker project. It uses Python tooling. It uses a pipeline with Meta's Muse models for writing, vision critique and concept art.

This is the main repository.

A second repository holds only the Meta Global AI Developer Hackathon work:

- github.com/NayilRArana/primordial-paradox-ember

## Meta Global AI Developer Hackathon 2026

This project is an entry to the Meta Global AI Developer Hackathon 2026.

The Muse Ember part started on 2026-11-28. The project owner stated a 10 USD credit for that work. That amount is not recorded in this repo.

Earlier Muse Ember edits were made on 2026-11-25 and 2026-11-26. They covered balance, TALK and dialogue changes.

The backup files were named `.bak-20261125-ember` and `.bak-20261126-ember2`.

Those earlier edits are part of the baseline commit. They are described in `knowledge/ember_sweep_2026-11-25/CHANGES.md`.

Work from 2026-11-28 onward is in the commits after the baseline. There is one commit per lane.

Node routing is in `knowledge/NODE-ROUTING-2026-11-30.md`.

## The game

Primordial Paradox is a retro role playing game in the style of the 8-bit NES. It was built in GameMaker (LTS2026 runtime) at 256 by 240 pixels.

Greek gods are reincarnated in modern England. A hurricane batters Southampton's Town Quay. Percy (Poseidon reborn) and Captain Morgan are possessed and are causing it. Zander (Zeus), Konrad (Kronos) and Hadrian (Hades) have to stop them.

The opening is set in "SOUTHAMPTON, ENGLAND. OCTOBER 2027." (`data/intro_text.json`) and the project starts on the map `ship_small` (`data/project.json`).

A fight is a bullet-hell dodge plus a conversation. Bullet-hell means avoiding many projectiles. The battle menu has five commands (`game/scripts/pp_battle_commands/pp_battle_commands.gml`): FIGHT, POWER, TALK, SPARE and ITEM. You end a fight in one of two ways:

* TALK to the enemy and answer well to fill its MERCY meter (a measure of forgiveness), then SPARE it.
* Take its HP to zero. It is then recorded as a kill, and kills change the rest of the game (see "Game systems").

## Controls

These controls come from the project's earlier README, `README-PROJECT.md` in the ember repo.

Use the arrow keys to move. Press Z to confirm. Press X to cancel.

- Press Enter to start and to send messages in the TALK box.
- Hold X to skip the credits.

You can read the intro crawl three times faster by holding Z. This is noted in `arananet/manager/STATE.md` of the author's workspace. It has not been re-checked in code here.

## Tools

Python is for tooling only. It covers data gates, art and music pipelines, the test suite, and the build scripts.

The game itself uses GML plus JSON data in `data/`. The file `tools/sync_data.py` mirrors that data into the game's datafiles folder.

## Game systems

Each item below names the file that holds it. It also names the test that pins it.

"Built" means it is in the source.

The author's notes show which items were compiled into a build. They also show which items were only tested headlessly. See "Known failing tests and unverified areas".

* **Battle commands and TALK mercy.** FIGHT, POWER, TALK, SPARE, ITEM. TALK is typed text judged for kindness and hostility: Tab offers suggestions, repeated lines are refused, an insult shakes the screen, the MERCY bar eases up and shows a number (`knowledge/MERCY-V2-PROGRESS-2026-11-28.md`).

  An offline keyword judge covers play with no network (`data/talk_offline.json`, `tests/test_talk_offline.py`); the live path goes through `tools/ai_bridge.py`. Muse Ember critiqued the offline scoring rules and listed five exploits (negation gaming, kindness stacking and others) in `knowledge/polish_ember_log_mercy.md`.

* **Percy's patterns by mercy band.** Percy has three mercy bands starting at 0, 34 and 67 percent (`mercy_bands` in `data/enemies/all.json`). Speed multiplier rises per band and is capped at 1.3; the effect power rises 1, 2, 3.

  His three patterns, Tide Breaker (`percy_rain`), The Tide Turns (`percy_wall`) and The Whole Sea (`percy_fan`), each rename themselves per band (for example STORM ANSWERS, THE DEEP CALLS, ABYSSAL CROWN), flash a 30 step telegraph before any strike, and never keep more than 4 hazards alive (`tests/test_percy_godly.py`, `tools/gen_percy_patterns.py`, `tools/sim_attack_fairness.py`). The author's notes record the owner calling the redone attacks "pretty good".

* **Morality and kill tiers.** `data/project.json` sets `kill_tiers` [1, 3, 6] and four route labels: undecided, mercy, blooded, genocide. The kill tier (0 to 3) is read by dialogue, Percy's variants, the corruption table and the heat system.

  `tests/test_morality.py` checks that Percy has a variant per tier (plus a pleading one for a pacifist) and that every regular enemy has three fear tiers of intro and TALK lines.

* **Fear.** As kills rise, regular enemies grow afraid: dialogue variants plus the Frightened and Terrified statuses (`data/status_effects.json`, which holds 22 status effects in total).

* **Sky Splitter unlock.** The power `sky_splitter` is locked behind the flag `all_encounters_killed`, which is set when every counted encounter has a `kill_<id>` flag and nothing was spared. It has power 20 against Percy's 40 hp, so it matters but is not an instant kill (`tests/test_morality.py`).

  A Kirin variant (`sky_splitter_kirin`, power 22, damage cap 30) plays a lightning dragon effect; its two sound cues are built by `tools/sfx.py` (`tests/test_kirin_calm_equip.py`).

* **Equipment.** An equipment menu lets the player equip owned weapons; items carry `own_flag` and `equip_flag`. Dad's Good Knife is the default weapon; Master Bolt is owned from kill tier 2 (`own_kill_tier` in `data/items.json`) and is the weapon both Sky Splitter powers require.

  Static Jab is Zander's own base lightning power (it replaced a borrowed Tide Step); Tide Step belongs to Percy (`tests/test_corruption.py`).

* **Flintlock ring reticle.** Percy's Flintlock is a weapon with the `reticle` action, taken from Percy only on the kill routes: 3 shots, a shrinking ring you stop over a centre ring, a critical on a near perfect overlap (9 damage against 1 to 6 normally) and an automatic miss if the ring shrinks away (`data/items.json`, `tests/test_gun.py`, which reads the ring constants out of the GML).

  The first version was a sweeping bar; the ring replaced it on 2026-12-01 and the knife still uses the bar.

* **Corruption scaling.** The player's weapon and power damage are multiplied by the kill tier: weapon x1.0, 1.15, 1.3, 1.5 and power x1.0, 1.2, 1.4, 1.7, capped at 18, 24 and 30 for weapon, power and Kirin. It never scales enemies and tier 0 (spare route) is always x1.0 (`data/project.json`, `tests/test_corruption.py`).

  Flavour lines mark each tier rise.

* **Three save slots and save stars.** `pp_save_01.json` stays the original file (slot 1) with slots 2 and 3 added, a slot picker on the title, a save written before the credits on the kill route, and three save stars (quay start, bridge approach, ship deck) that save and heal (`tests/test_save_slots.py`, `tests/test_save.py`).

  The env var `PP_LOAD_SLOT=<1..3>` continues a slot automatically for scripted play (`game/scripts/pp_title/pp_title.gml`).

* **Calm world after all kills.** Once `all_encounters_killed` is set, the quay switches to a calm map: the storm HUD and weather go off, the Morgan and Percy navy set dressing is removed and pedestrians appear instead of encounters (`tests/test_calm_world.py`, `tests/test_kirin_calm_equip.py`). The Percy route is left untouched.

* **Pedestrians.** 22 pedestrian types on the quay (`tools/ped_roster.py`, written with Muse Ember in `knowledge/polish_ember_log_calm.md`): students, a chip shop owner, a pub landlord, a Pompey fan lost in the wrong city, the WI lady and so on.

  Each has hp, an attack pattern, an element and a signature status, and reacts with fear by kill tier. The author's notes put 8 pedestrian markers on the map.

* **Switchable comic substances and the dealer.** Eight comic, fictional items are flagged `substance` in `data/items.json`, and a dealer called Bargate Seagull Steve (shop name Quay Side Oddities) sells them. The whole feature is controlled by `substances_enabled` in `data/project.json` (currently `true`; `tests/test_calm_world.py` checks that the switch gates items, dealer and shop).

  Muse Ember's own safety critique in `knowledge/polish_ember_log_calm.md` recommended renaming several of them away from drug references; the items are still there behind the switch, and a Gemini review of the dealer copy was attempted and failed (see the logs), so the content decision is open.

* **Police heat.** Kills earn stars (thresholds 1, 2, 4, 7, 10 kills); heat runs 0 to 5, loses one level per 3600 calm steps, and applies on 5 maps (the quay, the high street and the Wessex Lane and car park maps). Roaming police patrol, chase (never faster than the hero) and start a fight on touch.

  Six police types map to heat (PCSO, Constable, Dog Unit, Armed Response, Riot Squad, and a Detective Inspector boss at heat 5), with 8 attack patterns (`tools/police_roster.py`, `tools/gen_police.py`, `tests/test_police.py`). It is in the source and was built on 2026-12-01.



## Concept art to NES sprite pipeline

Every pedestrian and other newly drawn character goes through the same stages. Each stage is a script in `tools/`.

### 1. Concept art from Muse Image

`tools/ped_sprites_gen.py concepts` asks Muse Image, through `tools/meta_client.py`, for several candidates per character. It uses a short plain brief.

`tools/meta_art.py` is the older single-asset version. It also asks SAM 3.1 for a cut. It writes a silhouette only when the model answer carried a box.

### 2. Our own NES palette quantiser

`ped_sprites_gen.py build` cuts the white background. It runs a palette-first k-means in RGB and snaps the result to the NES colours in `data/nes_palette.json`. It adds an outline ring and enforces 3 colours per 8x8 tile.

It then writes a strip of three frames, idle0, idle1 and hit, at 64x80 pixels.

`tools/quantize_concept.py` is the scene-level counterpart. It maps each 16x16 attribute area onto the scene's palette set, because that is the only mapping a NES picture chip can draw.

`tools/sprite_pipe.py` is the earlier general pipeline: segment, downscale, quantise, per tile solver and sheet assembly.

3. **Ember vision scoring.** `ped_sprites_gen.py judge` builds a contact sheet per character. It asks Muse Ember, vision, to score each candidate, 1, through 10, for readability at small size, silhouette and retro look. A sample answer is in `knowledge/polish_ember_log_sprites.md`.

It returned scores and a one line reason per candidate.

4. **Install and gate.** `ped_sprites_gen.py install` copies the best strip into `game/sprites_src/enemies/<id>_big.png` with a json sidecar. The validators `tools/nes_check.py`, `tools/palette_synergy.py` and `tools/nes_audit_all.py` are the legality gates.

Their rules are not restated in the generator.

5. **Pedestrian sheets.** The calm quay has 22 pedestrian types, listed in `tools/ped_roster.py`. The author's state notes say each has its own 64x80 battle sheet made this way and an overworld sheet of 30 frames, `ped_ow_v1`.

The overworld sheet's generator is not one of the scripts I read, so treat that second part as uncertain.

Every Muse Image and Muse Ember call made by the generator is appended to `knowledge/polish_ember_log_sprites.md`.

## OpenStreetMap to map pipeline

Only the tools below exist. Nothing here claims a one click "OSM to finished level".

* `tools/osm_to_map.py` gets OpenStreetMap data once for each place through the Overpass API. The results are cached under `data/osm_cache/`.

The script classifies roads, buildings, water, parks, railways and quays. It draws them onto a 16x16 tile grid at about 8 m per tile.

It simplifies the result to a Final Fantasy style layout. It writes a Tiled JSON map and a 3x preview PNG in flat placeholder colours.

Three places are configured: Westminster (Big Ben), Winchester High Street and Southampton Town Quay. The ODbL attribution is written into every output. Google Maps data is not used.

* The shipped levels are then **authored**, informed by that draft.

`tools/make_quay_town.py` reads a hand edited layout file (`tools/quay_town_layout.txt`). That file carries `osm` link lines pointing at OSM door tiles.

The script writes provenance to `data/maps/LEVEL-PROVENANCE.json`.

* The intro car park was rebuilt on 2026-11-29 from specific OSM elements.

These are the surface car park way, the entrance swing gate node, three bollard nodes and a tactile paving node. All are listed with ids in `knowledge/ART-OSM-CARPARK-2026-11-29.md`.

`tools/make_car_park.py` paints it with the existing Wessex court tile sheet. The downloaded elements are in `data/maps/osm/montefiore_parking_2026-11-29.json`.

* Raw OSM extracts used by the levels are kept in `data/maps/osm/`.

The map ids in `data/maps/all.json` today are: ship_small, ship_cabin, southampton_town_quay, quay_dock_office, drive_m4_corridor, wessex_lane_montefiore, southampton_high_street, wessex_lane_montefiore_court, halls_car_park.

## Node roles

The work ran across several model and compute nodes. This kept a single credit pool from stalling it (`knowledge/NODE-ROUTING-2026-11-30.md`):

| Node | What it did here | How |
| --- | --- | --- |
| Muse Ember (`muse-ember-1.0`) | Dialogue and pattern drafts, enemy and pedestrian copy, vision critique of sprites and screenshots | `tools/meta_client.py`, plain text numbered lists (JSON requests failed; its English is stiff, so a person or Claude chooses and edits) |
| Muse Image (`muse-image-1.0`) | Concept art for sprites | `tools/meta_client.py` image calls, then our quantiser |
| Gemini | An independent second opinion on text and design | `tools/ai_client.py` with `PP_AI_BACKEND=gemini`; it timed out, returned 503 or (on 2026-12-01) a quota error 429 on many attempts, so several lane reviews were never obtained |
| Kaggle | GPU notebooks for batch image candidates and segmentation | `tools/kaggle_r7.py`, `tools/kaggle/`; no log I read records a Kaggle run inside the Ember window, so treat its role there as available but unproven |
| Pine (cloud Linux sandbox) | The Python test suite, sharded | `tools/run_tests.py` drives it through a `pine_offload.py` that lives in the author's workspace, not in this repo |
| Claude | Coordinator: plans, reviews, integrates and writes what Ember cannot | |
| Hermes | A set of cheap worker agents the project used earlier; unavailable now (out of credits), so the Claude subagents did that work | |

Our routing rules are:

* Draft with Ember first.
* Run tests on Pine, rather than locally.
* Batch art through Muse Image or Kaggle.
* Ask Gemini for a second opinion, with short prompts.
* Log every node call in `knowledge/polish_*_log_*.md`.

## How it was tested

* **Unit and data tests (pytest).** The suite is under `tests/` and is configured by `pytest.ini`. It defines four markers (`windows_only`, `host_png_bytes`, `needs_git_checkout`, `monorepo`), and a marker skips a test with a stated reason when the host cannot run it. Most game tests read the GML source and the JSON data, and the engine cannot be run headless.
* **Latest full run on Pine, 2026-11-30:** three shards, 2883 passed and 77 failed (shard results 932 / 26, 1005 / 42 and 946 / 9). Three tests were deselected on Pine (`test_mix_check_v3` slice run and two `test_project` freshness tests), and wall time per shard was about 3 to 4.5 minutes. The raw results are the files `offload-full3-0.json` to `offload-full3-2.json` in the author's Pine results folder (not in this repo), which record an estimated compute cost of about 0.035 USD for the three shards and a separate model cost field of about 0.41 USD, which I report without verifying.
* **`tools/check_data.py`.** It runs schema, range and reference checks over every data file, and it also simulates every bullet pattern with the engine's own rules (the 900 step cap, the 24 pixel spawn exclusion, the declared hazard count). It passed on this tree when this README was written (`check_data: all files pass`).
* **Scripted playtests.** The real game window is driven with key presses and screenshots by `tools/play_quay_demo.py` (title, Continue slot 1, FIGHT a rat to the kill), `tools/play_quay_demo_calm.py` (loads a seeded save through `PP_LOAD_SLOT` and shows the calm quay with pedestrians and police), `tools/play_quay_ped.py` (walk to a pedestrian and fight it), `tools/play_quay_dealer.py` (talk to the dealer, open the shop) and `tools/play_encounter_walk.py`. These need Windows, a built game and the idle gate, and I did not re-run them for this README.
* **Real bugs these caught** (from the author's notes). The police spawn code read `map.width` when the real field is `map.w`, this crashed on the first kill on the quay, and `play_quay_demo.py` found it before it was fixed in source and rebuilt. The six once-only side fights never started because they were `battle` triggers that fire only on CONFIRM, `play_encounter_walk.py` found them, and they were fixed by making them walkable markers (`knowledge/ENCOUNTERS-PROGRESS-2026-11-28.md`); a user report that Percy was missing from the party after Continue was traced to a save never being written before the credits and was checked by a headless roster simulation, not scripted play, and Muse Ember vision also flagged HUD clipping and an unaffordable shop in screenshots (`knowledge/polish_ember_log_playtest2.md`), which were not triaged.



## Known failing tests and unverified areas

Honest status as of 2026-12-01.

**Failing on the last Pine run (77).**

By file:
- test_bake_meta 7,
- test_demo_overlay 9,
- test_event_audio_map 6,
- test_project 5,
- test_scene_palette_set 4,
- test_demo_cut_180 3,
- test_final_battle 3,
- test_map_style 3,
- test_models_used 3,
- test_music_coverage 3,
- test_music_everywhere 3,
- and one or two each in test_cleanroom, test_fight_endings, test_judge_frames, test_ship_interior, test_talk_live_s5 and 18 other files.

The author's notes call these pre-existing or unrelated to the Ember lanes for:
- the weapon sprite tests in test_final_battle, test_demo_overlay, test_scene_palette_set, test_scene_palettes,
- the generators_current test in test_wessex_court (the script `tools/wire_s1_approach.py` would overwrite the dialogue rewrite and is slated for retirement),
- test_map_style, test_event_audio_map, test_storm_wind,
- the enemy_phases director name check,
- and a build inputs test that wants two Kirin sound files (kirin_gather.wav and kirin_strike.wav under the sfx audio folder) that have not been generated.

test_bake_meta fails because the baked Meta answers lack rows for newly added reachable cards. It needs a live key bake.

The remaining failures were not individually triaged. A note from an earlier Pine run says many are gaps of the slim upload (no audio, caches or generated mirrors), so confirm any one on Windows before acting.

**Unverified.**

The author's notes say most of the newest systems are in a build. They have not been played through by the project owner.

These systems are:

- Picker and save stars
- Result box paging
- Sound effects
- Sky Splitter unlock
- Ring gun
- Police heat
- Calm quay

Gemini reviews for the calm world, police and several other lanes were not obtained. Full local suite re-runs after the last lanes are not recorded.

Open design items include the Konrad post-boss unlock flag, Percy still dropping Tide Step as a reward, a fourth party slot and wiring the remaining Percy sound effects.

## Build and run

Windows only. You need GameMaker LTS2026 installed and signed in once. The author uses runtime 2026.0.0.23.

Command line builds need the IDE's licence. See `knowledge/igor-cli.md` for details.

```sh
python -m venv .venv
.venv\Scripts\python -m pip install -r tools\requirements.txt
python tools/check_data.py
powershell -NoProfile -ExecutionPolicy Bypass -File tools/run.ps1
```

`tools/run.ps1` checks the data, regenerates the project files, and builds with Igor. It then launches the game.

Use these flags to change that flow:

- `-Compile` builds only
- `-SkipChecks` skips the Python gates
- `-NoBridge` does not start the TALK bridge

Exit codes are 0 built, 1 a check failed, 2 GameMaker or the licence is missing, and 3 Igor failed. A WebAssembly build is `tools/build_web.py`. See `knowledge/WEB-BUILD.md`.

Offline play needs no key. Set `PP_AI_BACKEND=mock` for the tooling. Set `PP_AI_MODE=replay` so TALK serves recorded answers from `data/ai_cache`.

Live calls read keys from environment variables. Use `MODEL_API_KEY` or `META_API_KEY` for Meta, and `GEMINI_API_KEY` for Gemini. Never put a key in a file.

Regenerate generated data with the lane scripts.

For example, run `python tools/gen_percy_patterns.py`, then run `python tools/sync_data.py`.

Run `python -m pytest tests -q` for the suite. Or run `python tools/run_tests.py` to use Pine.

## Layout

* `game/` holds the GameMaker project. It includes `PrimordialParadox.yyp`, 33 script folders under `scripts/`, 4 objects, 4 rooms, and a datafiles folder generated from `data/`.
* `data/` holds the game data as JSON. It includes enemies, encounters, dialogue, items, powers, patterns, maps, flags, project settings, credits, and recorded AI answers.
* `tools/` holds the Python tooling, generators, validators, and playtest drivers named above.
* `tests/` holds the pytest suite.
* `knowledge/` holds design notes, audits, and the per lane Muse Ember logs under `polish_ember_log_*.md`.
* `specs/` and `docs/` hold specifications and longer write ups, for example `docs/AI-BRIDGE.md`.
* `output/` and `build/` are generated and are not in git.

## Credits and licences

(c) 2026 Nayil Arana (see `LICENCE`). Made for the Meta Global AI Developer Hackathon 2026.

Press Start 2P (SIL Open Font Licence 1.1, in `knowledge/licences/`), map data (c) OpenStreetMap contributors under ODbL 1.0, GameMaker LTS2026 by YoYo Games.

The in game credits roll lives in `data/credits.json`.

## Generated gate results (main repo only)

The block below is written by `python tools/readme_badges.py --write`. It is verified by `--verify`.

It was generated on an earlier tree. It can lag behind the text above. Re-run the tool to refresh it.

<!-- README-BADGES:START -->

## Checks on this tree

These are the four commands the submission checklist tells a reader to run. No badge here is typed by hand: `python tools/readme_badges.py --write` runs every gate, renders one picture per gate from that run, and rewrites this section, and `--verify` refuses a page that disagrees with the tree. A red badge is a gate that is failing today, and it is left red on purpose.

| gate | badge | command | result |
| --- | --- | --- | --- |
| check_data | ![check_data](docs/badges/check_data.svg) | `python tools/check_data.py` | PASS |
| check_cleanroom | ![check_cleanroom](docs/badges/check_cleanroom.svg) | `python tools/check_cleanroom.py` | PASS |
| nes_audit_all | ![nes_audit_all](docs/badges/nes_audit_all.svg) | `python tools/nes_audit_all.py` | FAIL |
| play_demo --check | ![play_demo --check](docs/badges/play_demo_check.svg) | `python tools/play_demo.py --check` | FAIL |

## The pass lines, as the gates print them

The table above is the verdict; these are the last lines the two data gates printed when this section was written. Nothing here is typed in, so a gate that failed on this tree shows the line it failed with, and `python tools/readme_badges.py --verify` refuses a page whose lines a fresh run does not print.

```text
check_data: all files pass
check_cleanroom: no study reference, no foreign name, no foreign phrase, every module reviewed
```

## NES limits, enforced in code

The 8 bit look is a hardware budget, not a filter. The chip draws 256 by 240 pixels out of 8 by 8 pixel tiles and 16 by 16 pixel attribute areas, and shows at most 25 colours at once. Every number below is read out of the file it names when this section is written, so the page cannot drift away from the code.

What the engine enforces while the game runs:

* `game/scripts/pp_config/pp_config.gml` holds the frame at PP_FRAME_W 256 by PP_FRAME_H 240, the dodge arena at PP_ARENA_W 160 by PP_ARENA_H 100, the 8 pixel marker and the PP_ARENA_CAP_STEPS 900 cap, and no magic number lives outside that file and `data/`.
* `game/scripts/pp_look/pp_look.gml` resolves a colour role only inside the palette set the room declares. A role the set does not carry draws as PP_COLOUR_MISSING and is logged, because a fallback to the master palette would spend a colour past the 16 a screen may hold.
* `game/scripts/pp_data/pp_data.gml` turns a palette index into a drawing colour through `data/palette_ppu.json` and returns PP_COLOUR_MISSING for an index that is out of range, so a colour drawn at run time is a Ricoh 2C02 output and never a design colour.

What the checkers prove, over the pixels:

* `tools/nes_check.py` checks one sheet or one layer: every pixel is an output of the chip, the image cuts into 8 pixel tiles, a sprite tile carries 3 opaque colours, an attribute area carries 3 plus the shared backdrop, and the image stays at or under 25 colours. It reads its palette from `data/nes_palette.json`.
* `tools/nes_composite_check.py` checks one finished 256 by 240 frame with both layers together: 4 background palettes and 4 sprite palettes as a set cover, 8 sprites on any scanline, 64 in OAM, 25 colours.
* `tools/nes_audit_all.py` runs both over every art source and every 256 by 240 frame, and fails on a gated file. Its last run on this tree is the nes_audit_all row above.
* `tools/check_runtime_palette.py` covers what no picture can: the flat rectangles and glyphs the game draws at run time, resolved through the palette table above.

How to check it yourself:

```sh
python tools/check_data.py
python tools/check_cleanroom.py
python tools/nes_audit_all.py --quiet
python tools/readme_badges.py --verify
```

Exit 0 means pass, and nothing else does. check_data holds every data file to its schema, its ranges and its references, and simulates every bullet recipe with the engine's own rules. check_cleanroom refuses a study path, a foreign name, a foreign phrase and a module with no review row in `knowledge/CLEANROOM-REVIEW.md`. Its one exemption is generated geography: a card such as `data/maps/real_places.json` carries OpenStreetMap road and water names, and only those name lists are exempt, on evidence inside the file, with the count printed on every run.

## The local AI bridge, in this repo

The verdict in the TALK box comes from a service on this machine, and its wiring is in this tree rather than in a recording. Every path below is resolved against this checkout when this section is written:

* `tools/ai_bridge.py` is the whole server: Python standard library only, bound to `127.0.0.1` on port 8791, one deadline per request. Its ladder is tried in order, and every answer carries the rung that gave it, one of meta, open-weights, replay, fallback.
* `tools/meta_client.py` is the Meta rung: structured output against the schema built from the judge file, and no key means the rung is labelled unavailable and nothing is sent.
* `data/talk/sailor_judge.json` holds the system text, the line limits, the verdict map and the local model id, so the model picks a word and the data file decides the WILL number.
* `data/ai_cache/bridge` holds the recorded answers the replay rung serves, which is the path the demo plays with the network off.
* `tools/talk_scene_probe.py` makes the two real calls by hand and prints the rows the dialogue box would draw, and it refuses any host that is not loopback before it sends a byte.
* `tools/run.ps1` starts the bridge, checks the data, builds the project, launches the game and stops the bridge when the window closes.
* `docs/AI-BRIDGE.md` is the long page: the ladder rung by rung, what was measured on this PC, and what is not proven.
* `docs/REVIEW-CHECKLIST.md` is the picture review gate: a reviewer rejects a full colour frame and requires the palette and sprite limits above, and `tools/review_gate.py` is the one command that runs it over a file.

Build and start, from the repository root:

```sh
python tools/ai_bridge.py --selftest
python tools/talk_scene_probe.py --offline
python tools/ai_bridge.py --serve --warm
powershell -NoProfile -ExecutionPolicy Bypass -File tools/run.ps1
```

`--selftest` prints one line per rung without spending a Meta call; `--offline` opens no socket at all; `--serve --warm` is the server the last line starts; and `tools/run.ps1` is the whole build, from the data checks through Igor to the running game. `PP_AI_MODE=replay` starts the ladder at the recorded rung, which is why the demo plays with no network and no model loaded.

## The bake receipts

The credits say a Meta model wrote the scenes and judged the TALK box, and the sections above say which files call it. This is where the numbers behind those credits are receipted, so a reader re-reads a source instead of believing a sentence:

* `data/receipts/meta_receipts.jsonl` is the ledger: 52 receipt(s), measured 28, computed 15, inferred 9. Every line names the source file, the locator inside it and that file's sha256.
* The three numbers the Morgan shot's verdict window draws are one record in `data/meta_bake.json` under `bake.counts` and in this ledger: `meta.model_calls` 39 (measured, receipt `rcpt-251b374f891a4346`), `meta.live_rows` 29 (measured, receipt `rcpt-d1db708a974773f3`), `meta.live_share_pct` 74.4% (computed, receipt `rcpt-4bc41a3d6ef0324b`). The same numbers, labels and receipt ids are on the frame, so a reader can hold the shot against this line.
* `tools/receipts.py` writes the receipts, and its three labels are the only ones allowed: measured is a value read out of a committed file and re-hashable from it, computed is arithmetic over numbers measured in the same ledger, and inferred means no file records the value and the receipt says so in words.
* `tools/check_receipts.py` is the verifier. It exits 0 only when every receipt resolves, and a receipt whose source changed after it was written is a NOTE that asks for a re-issue rather than a pass. Run it with no argument and it re-reads the newest take verify file that carries a `meta_numbers` block, one number at a time.
* The picture below is drawn from those ledger rows by `python tools/readme_badges.py --write`, so it shows the receipts the file holds and cannot show one it does not. `--verify` refuses the page when the picture is missing or was drawn for a ledger of another size, and refuses the sentence above when the label counts moved. An edit inside one line keeps that size, so the picture follows the next `--write` rather than the page.

![bake receipts](docs/bake_receipts.png)

The reference Meta art run is the title backdrop. Its small files are tracked in `knowledge/meta_art_reference/title_backdrop_c1`, so a fresh clone holds the same evidence without running anything, and the same run is written to `output/meta_art/title_backdrop/c1`, a local folder git ignores, which is why that one path is exempt from the on disk check. The tracked answer in it, `cached_response.json`, says network true and was recorded 2026-10-27T08:58:17Z.

The prose on this page is written by `muse-ember-1.0` through `tools/readme_meta.py`; the table above, the pass lines under it, the limits section, the bridge section, the receipts section, the receipts picture and the badges are written by `python tools/readme_badges.py --write`. Each tool keeps out of the other's region of the file.
<!-- README-BADGES:END -->

<!-- readme-author: muse-ember-1.0 body-sha256: 692b04da1546adf67eeb38a4a80fcfa6bc7217835d0b7870bfe6d08bf14df153 -->
