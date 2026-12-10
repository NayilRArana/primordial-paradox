# Primordial Paradox

It's a retro NES style role playing game. It's about reincarnated Greek gods on Southampton's Town Quay.

You win fights by talking. You also win them by hitting.

It's a GameMaker project. It uses Python tooling. It uses a pipeline with Meta's Muse models for writing, vision critique and concept art.

This is the main repository.

I direct the project. I make the taste calls. A fleet of AI agents wrote the code, art, music and tests, as `BUILT-WITH-AGENTS.md` explains.

A second repository holds only the Meta Global AI Developer Hackathon work:

- github.com/NayilRArana/primordial-paradox-ember

## Meta Global AI Developer Hackathon 2026

This is my entry to the Meta Global AI Developer Hackathon 2026.

The Muse Ember part started on 2026-11-28. I stated a 10 USD credit for that work. It isn't recorded in this repo.

Earlier Muse Ember edits were made on 2026-11-25 and 2026-11-26. They covered balance, TALK and dialogue changes.

The backup files were named `.bak-20261125-ember` and `.bak-20261126-ember2`. Those earlier edits form part of the baseline commit. They're described in `knowledge/ember_sweep_2026-11-25/CHANGES.md`.

Work from 2026-11-28 onward sits in the commits after the baseline. There's one commit per lane. Node routing is in `knowledge/NODE-ROUTING-2026-11-30.md`.

## The game

Primordial Paradox is a retro role playing game in the style of the 8-bit NES.

It runs in GameMaker (LTS2026 runtime) at 256 by 240 pixels. On desktop, it's drawn at 3 times size.

Greek gods have been reincarnated in modern England. It's October 2027, and a hurricane is battering Southampton's Town Quay.

Percy (Poseidon reborn) and Captain Morgan are possessed, and they're causing it. Zander (Zeus), Konrad (Kronos) and Hadrian (Hades) have to stop them.

The opening text reads "SOUTHAMPTON, ENGLAND. OCTOBER 2027." (`data/intro_text.json`) The project starts on the map `ship_small` (`data/project.json`).

A fight is a bullet-hell dodge plus a conversation. Bullet-hell means you steer a small marker through many projectiles.

The battle menu has six commands: FIGHT, POWER, TALK, SPARE, ITEM and EQUIP (`game/scripts/pp_battle_commands/pp_battle_commands.gml`).

You end a fight in one of two ways:

* TALK to the enemy and answer well to fill its MERCY meter (a measure of forgiveness), then SPARE it.
* Take its HP to zero. It is then recorded as a kill, and kills change the rest of the game (see "Game systems").

| | |
| --- | --- |
| ![Deck Rat battle, READING the TALK answer](docs/screenshots/title.png) | ![Town Quay overworld in the hurricane](docs/screenshots/quay-overworld.png) |
| A Deck Rat fight at the TALK step: the rat holds up a biscuit and the box says READING while the verdict comes back. | Town Quay in the storm. The HEAT and MERCY readout sits top right. The layout started from Southampton OpenStreetMap data and was then edited by hand. |
| ![A rat fight, TALK box open](docs/screenshots/battle-rat-talk.png) | ![Captain Percy Skye on the pier](docs/screenshots/pier-percy.png) |
| The fight command menu: FIGHT, POWER, TALK, SPARE, ITEM and EQUIP, with the held weapon (Dad's Good Knife) underneath. | The quay dock: the hero on the bridge over the water, with the HEAT and MERCY readout top right. |

Every picture in this README is a frame the game or its own offline renderer produced. Gameplay frames are cropped from window captures of the builds of 2026-12-04 to 2026-12-09, taken by the scripted drivers in `tools/` (see "How it was tested"). The map pictures are offline composites drawn from the committed map data by `tools/render_map_shot.py`, which never opens the game.

## Controls

These controls come from the project's earlier README, `README-PROJECT.md`, in the ember repo.

Use the arrow keys to move. Press Z to confirm. Press X to cancel.

- Press Enter to start and to send messages in the TALK box.
- Hold X to skip the credits.

Hold Z to read the intro crawl three times faster. It's noted in `arananet/manager/STATE.md` in my workspace. I haven't re-checked it in code here.

## Tools

I've kept Python for tooling only. It covers:

- data gates
- art and music pipelines
- the test suite
- the build scripts

The game itself uses GML plus JSON data in `data/`. The file `tools/sync_data.py` mirrors that data into the game's datafiles folder.

## What is new since the hackathon baseline

The baseline commit is the pre-event snapshot from 2026-10-25. I've listed the changes after it below, in the order they landed.

Each item names the file that holds it.

* **Live TALK judging is the default.** The verdict in the TALK box comes from a live model through `tools/ai_bridge.py`. A persona and a scoring rubric were built for every talkable character from its card data. Replay stays as an explicit mode. It's labeled LIVE, LOCAL, RECORDED or FALLBACK, so you can see where it came from. The write-up is in `knowledge/round2-2026-12-02/FINAL-REPORT-R17.md`.

* **Percy joins your party.** Percy joins your party if you spare Percy at the bridge. The scene `quay_percy_spare` sets the flag `percy_recruited`. He becomes the fourth party row (`data/characters/party.json`). Konrad and Hadrian are still story hooks only.

* **A real boss intro for Percy.** The fight opens on a splash card ("PERCY SKYE, Reincarnation of Poseidon, PRESS Z"). Both fighters are drawn whole. A sunset sits behind the battle.

* **New Percy battle art and overworld art.** Percy is whole in all four walking directions. His battle sprite carries the trident and the flintlock. My notes call the battle sheet partial. The wired image check rejected it twice on weapon legibility at 24 by 32 pixels.

* **Weapons, equipment and a reticle gun.** The game has an EQUIP command. It has equip highlights and item descriptions. It has Master Bolt. It has Percy's Flintlock with its ring reticle.

* **Corruption and fear.** Kills scale your damage. Regular enemies grow afraid (see "Game systems"). Heat also feeds fear from level 3.

* **Police heat.** This includes stars and patrols. It includes six police types. It includes eight attack patterns on five maps.

* **A calm world.** After every encounter is cleared, the quay changes into a quiet town. It has 22 pedestrian types.

* **Three save slots and save stars.**

* **Sound.** 28 sound effects are listed in `data/audio.json`. Among them are the kirin gather and strike, footsteps, hits, menu sounds, the save jingle and an alarm.

* **A new car park, Wessex Lane and a high street.** These were rebuilt from OpenStreetMap elements (see "OpenStreetMap to map pipeline").

* **A folder of 50 bullet sprites** and a clipping sweep over all 27 bullet patterns, from round 16.



## Art style

I treated the look as a hardware budget. The NES picture chip draws 256 by 240 pixels from 8 by 8 pixel tiles and 16 by 16 pixel attribute areas. It shows at most 25 colours at once.

Every sprite tile carries 3 opaque colours. The rules are enforced in code (see "NES limits, enforced in code" below). A picture that breaks them fails a gate, so it doesn't ship.

Art direction, in plain words:

* Overworld characters are 16 by 24 pixel sprites. The earlier ones were 16 by 16. Pedestrians get a 64 by 80 pixel battle sheet each.
* Portraits and big battle sprites are drawn from concept art. They're then cut to the NES palette by our own quantiser (see "Concept art to NES sprite pipeline").
* Rooms and maps keep to the palette set their scene declares. A street, a ship and a car park each have their own colours.
* The target sheet below compares three treatments of one room. A is Earthbound beginnings (big heads, simple shapes, warm colour). B is late NES polish (bold outlines, three tone shading from the top left) and C is understated clarity (clean silhouettes, little shading).

| |
| --- |
| ![Art target sheet with three treatments of one room](docs/screenshots/art-style-target-sheet.png) |
| One frame, three directions, at 3 times and at 1 times. Every pixel is NES legal. |

Before and after for the Percy overworld sprites is in `docs/art-b-percy-before-after-3x.png`, and the character concept sheets the sprites came from are in `knowledge/round2-2026-12-02/contact-wardrobe.png`.

| | |
| --- | --- |
| ![Street with pedestrians](docs/screenshots/street-pedestrians.png) | ![Percy's boss intro line on the bridge](docs/screenshots/pier-percy-dialogue.png) |
| The high street with pedestrians who each have their own battle sheet. | A dialogue box with Percy's portrait. |
| ![Boss intro splash](docs/screenshots/boss-intro-splash.png) | ![Percy battle](docs/screenshots/battle-percy.png) |
| The boss intro card. | The battle against Percy, with the sunset scene strip behind him. |

## The world

There are 9 maps. My notes list their ids in `data/maps/all.json` as: ship_small, ship_cabin, southampton_town_quay, quay_dock_office, drive_m4_corridor, wessex_lane_montefiore, southampton_high_street, wessex_lane_montefiore_court and halls_car_park.

The quay and the car park come from OpenStreetMap data. They're then laid out by hand.

| | |
| --- | --- |
| ![Halls car park](docs/screenshots/map-halls-car-park.png) | ![Wessex Lane court](docs/screenshots/map-wessex-court.png) |
| `halls_car_park`, rebuilt on 2026-11-29 from specific OpenStreetMap elements. | `wessex_lane_montefiore_court`, painted with the Wessex court tile sheet. |
| ![Southampton high street](docs/screenshots/map-high-street.png) | ![Wessex Lane interior](docs/screenshots/map-wessex-lane.png) |
| `southampton_high_street`, a long street scrolled top to bottom. | `wessex_lane_montefiore`, the interior. |
| ![The M4 drive](docs/screenshots/drive-corridor.png) | |
| `drive_m4_corridor`, the drive, with the hero crossing it. | |

## Music and sound

The game has 19 music cues. It's roughly one for each scene. `data/audio.json` lists them: Title Theme, The Drive, Harbor Storm, Navy Sailors, Small Ship, Percy Possessed, Prometheus Explains, Dead Rising, The Data Center, Hector Warden of the Dead, Rush to Prison, One North Quay, Titan Employees, Kronos, Entropy, Mercy, Ouranos, Boarding and Harbor Calm.

When the scene changes, a cue crossfades over 30 game steps. The same file holds the 28 sound effects. The music files and the sound-effect files are in `assets/audio/`.

A fix on 2026-11-02 made every scene start its music at full level. Earlier, post-title cues started at gain 0 and never ramped up.

`tools/audio_meter.py` and `tools/audio_route_report.py` measure what the game really plays on Windows.

## Game systems

Each item names the file that holds it. It also names the test that pins it.

"Built" means it's in the source.

My notes show which items were compiled into a build. They also show which items were only tested headlessly. See "Known failing tests and unverified areas".

* **Battle commands and TALK mercy.** The commands are FIGHT, POWER, TALK, SPARE, ITEM and EQUIP. TALK is typed text. The game judges it for kindness and hostility.

  Tab offers suggestions. Repeated lines are refused. An insult shakes the screen. The MERCY bar eases up and shows a number (`knowledge/MERCY-V2-PROGRESS-2026-11-28.md`).

  An offline keyword judge covers play with no network (`data/talk_offline.json`, `tests/test_talk_offline.py`). The live path goes through `tools/ai_bridge.py`. Muse Ember critiqued the offline scoring rules. It listed five exploits, including negation gaming and kindness stacking, in `knowledge/polish_ember_log_mercy.md`.

* **Percy's patterns by mercy band.** Percy has three mercy bands. They start at 0, 34 and 67 percent (`mercy_bands` in `data/enemies/all.json`).

  The speed multiplier rises per band. It's capped at 1.3. The effect power rises 1, 2, 3.

His three patterns are Tide Breaker (`percy_rain`), The Tide Turns (`percy_wall`) and The Whole Sea (`percy_fan`). Each one renames itself per band. Examples include STORM ANSWERS, THE DEEP CALLS and ABYSSAL CROWN.

Each pattern flashes a 30 step telegraph before any strike. It never keeps more than 4 hazards alive. The files are (`tests/test_percy_godly.py`, `tools/gen_percy_patterns.py`, `tools/sim_attack_fairness.py`).

I've kept my notes on this. They record me calling the redone attacks "pretty good".

* **Morality and kill tiers.** `data/project.json` sets `kill_tiers` [1, 3, 6] and four route labels: undecided, mercy, blooded, genocide. The kill tier, from 0 to 3, it's read by dialogue, Percy's variants, the corruption table and the heat system.

`tests/test_morality.py` checks that Percy has a variant per tier, plus a pleading one for a pacifist. It also checks that every regular enemy has three fear tiers of intro and TALK lines.

* **Fear.** As kills rise, regular enemies grow afraid. This shows in dialogue variants, plus the Frightened and Terrified statuses. Those statuses are in `data/status_effects.json`, which holds 22 status effects in total.

* **Sky Splitter unlock.** The power `sky_splitter` stays locked behind the flag `all_encounters_killed`. It's set when every counted encounter has a `kill_<id>` flag. Nothing was spared.

  It has power 20 against Percy's 40 hp. It matters, and it isn't an instant kill (`tests/test_morality.py`).

  * A Kirin variant (`sky_splitter_kirin`, power 22, damage cap 30) plays a lightning dragon effect. `tools/sfx.py` built its two sound cues (`tests/test_kirin_calm_equip.py`).

* **Equipment.** An equipment menu lets the player equip owned weapons. Items carry `own_flag` and `equip_flag`.

  Dad's Good Knife is the default weapon. Master Bolt is owned from kill tier 2 (`own_kill_tier` in `data/items.json`). It's the weapon both Sky Splitter powers require.

  Static Jab is Zander's own base lightning power. I wanted it to replace a borrowed Tide Step. Tide Step belongs to Percy (`tests/test_corruption.py`).

* **Flintlock ring reticle.** Percy's Flintlock has the `reticle` action. The player gets it from Percy only on the kill routes, and it has 3 shots.

The player stops a shrinking ring over a centre ring. A near perfect overlap gives a critical for 9 damage, against 1 to 6 normally. It's an automatic miss if the ring shrinks away.

The data is in `data/items.json`, and `tests/test_gun.py` reads the ring constants out of the GML.

The first version was a sweeping bar. I replaced it with the ring on 2026-12-01. The knife still uses the bar.

* **Corruption scaling.** Weapon and power damage are multiplied by the kill tier. Weapon multipliers are x1.0, 1.15, 1.3, 1.5, and power multipliers are x1.0, 1.2, 1.4, 1.7.

Damage is capped at 18, 24 and 30 for weapon, power and Kirin.

Enemies are never scaled. Tier 0, the spare route, is always x1.0. Flavour lines mark each tier rise, and the files are `data/project.json` and `tests/test_corruption.py`.

* **Three save slots and save stars.**

`pp_save_01.json` stays the original file as slot 1, and slots 2 and 3 were added. The title has a slot picker. A save is written before the credits on the kill route.

Three save stars save and heal. They are at the quay start, the bridge approach, and the ship deck. The tests are `tests/test_save_slots.py` and `tests/test_save.py`.

The env var `PP_LOAD_SLOT=<1..3>` loads a slot automatically for scripted play. It's in `game/scripts/pp_title/pp_title.gml`.

* **Calm world after all kills.**

Once `all_encounters_killed` is set, the quay switches to a calm map. The storm HUD and weather go off. The Morgan and Percy navy set dressing is removed.

Pedestrians appear instead of encounters. The tests are `tests/test_calm_world.py` and `tests/test_kirin_calm_equip.py`. I left the Percy route untouched.

* **Pedestrians.**

22 pedestrian types appear on the quay. Muse Ember wrote `tools/ped_roster.py`. The log sits in `knowledge/polish_ember_log_calm.md`.

The types include students, a chip shop owner, a pub landlord, a Pompey fan lost in the wrong city, the WI lady and so on.

Each has hp, an attack pattern, an element and a signature status. Each reacts with fear by kill tier. My notes put 8 pedestrian markers on the map.

* **Switchable comic substances and the dealer.** Eight comic, fictional items are flagged `substance` in `data/items.json`. A dealer called Bargate Seagull Steve, shop name Quay Side Oddities, sells them. The whole feature is controlled by `substances_enabled` in `data/project.json`, currently `true`. `tests/test_calm_world.py` checks that the switch gates items, dealer and shop.

Muse Ember's own safety critique in `knowledge/polish_ember_log_calm.md` recommended renaming several of them away from drug references. They're still there behind the switch. A Gemini review of the dealer copy was attempted and failed, see the logs. So the content decision is open.

* **Police heat.** Kills earn stars, at thresholds 1, 2, 4, 7, 10 kills. Heat runs 0 to 5, loses one level per 3600 calm steps. It applies on 5 maps: the quay, the high street and the Wessex Lane and car park maps.

Roaming police patrol, chase at a speed never faster than the hero, and start a fight on touch.

Six police types map to heat. My notes list the police types:

- PCSO
- Constable
- Dog Unit
- Armed Response
- Riot Squad
- Detective Inspector boss at heat 5

There are 8 attack patterns.

The files are `tools/police_roster.py`, `tools/gen_police.py`, and `tests/test_police.py`.

It's in the source. It was built on 2026-12-01.

## Concept art to NES sprite pipeline

I wanted every pedestrian and every other newly drawn character to go through the same stages. Each stage is a script in `tools/`.

### 1. Concept art from Muse Image

`tools/ped_sprites_gen.py concepts` asks Muse Image, through `tools/meta_client.py`, for several candidates per character. It uses a short, plain brief.

`tools/meta_art.py` is the older, single-asset version. It also asks SAM 3.1 for a cut. It writes a silhouette only when the model answer carried a box.

### 2. Our own NES palette quantiser

`ped_sprites_gen.py build` cuts the white background. It runs a palette-first k-means in RGB and snaps the result to the NES colours in `data/nes_palette.json`. It adds an outline ring and enforces 3 colours per 8x8 tile.

It then writes a strip of three frames, idle0, idle1 and hit, at 64x80 pixels.

`tools/quantize_concept.py` is the scene-level counterpart. It maps each 16x16 attribute area onto the scene's palette set, because that's the only mapping a NES picture chip can draw.

`tools/sprite_pipe.py` is the earlier general pipeline:

- segment
- downscale
- quantise
- per tile solver
- sheet assembly

3. **Ember vision scoring.** `ped_sprites_gen.py judge` builds a contact sheet per character. It asks Muse Ember, vision, to score each candidate, 1, through 10, for readability at small size, silhouette and retro look.

A sample answer is in `knowledge/polish_ember_log_sprites.md`. It returned scores and a one line reason per candidate.

4. **Install and gate.** `ped_sprites_gen.py install` copies the best strip into `game/sprites_src/enemies/<id>_big.png` with a json sidecar. The validators `tools/nes_check.py`, `tools/palette_synergy.py` and `tools/nes_audit_all.py` are the legality gates.

The generator does not restate their rules.

5. **Pedestrian sheets.** The calm quay has 22 pedestrian types, listed in `tools/ped_roster.py`. My notes say each has its own 64x80 battle sheet made this way. Each also has an overworld sheet of 30 frames, `ped_ow_v1`.

That generator is not one of the scripts I've read. So I treat that second part as uncertain.

Every Muse Image and Muse Ember call made by the generator is appended to `knowledge/polish_ember_log_sprites.md`.

## OpenStreetMap to map pipeline

Only the tools below exist. My notes don't claim a one click "OSM to finished level". There's no magic button here.

* `tools/osm_to_map.py` gets OpenStreetMap data once for each place through the Overpass API. The Overpass API is the query service for OpenStreetMap. Results are cached under `data/osm_cache/`.

The script classifies roads, buildings, water, parks, railways and quays. It draws them onto a 16x16 tile grid at about 8 m per tile. It simplifies the result to a Final Fantasy style layout.

It writes a Tiled JSON map and a 3x preview PNG in flat placeholder colours. Three places are configured: Westminster (Big Ben), Winchester High Street and Southampton Town Quay. The ODbL (Open Database License) attribution is written into every output, and Google Maps data is not used.

* The shipped levels are then **authored**, informed by that draft. I wanted that step to stay manual.

`tools/make_quay_town.py` reads a hand edited layout file (`tools/quay_town_layout.txt`). That file carries `osm` link lines pointing at OSM door tiles. The script writes provenance to `data/maps/LEVEL-PROVENANCE.json`.

* I rebuilt the intro car park on 2026-11-29 from specific OSM elements. OSM is OpenStreetMap. In it, a way is a line of points and a node is a single point.

These are the surface car park way, the entrance swing gate node, three bollard nodes and a tactile paving node. They're all listed with ids in `knowledge/ART-OSM-CARPARK-2026-11-29.md`.

`tools/make_car_park.py` paints it with the existing Wessex court tile sheet. The downloaded elements are in `data/maps/osm/montefiore_parking_2026-11-29.json`.

* Raw OSM extracts used by the levels are kept in `data/maps/osm/`.

The map ids in `data/maps/all.json` today are:

- ship_small
- ship_cabin
- southampton_town_quay
- quay_dock_office
- drive_m4_corridor
- wessex_lane_montefiore
- southampton_high_street
- wessex_lane_montefiore_court
- halls_car_park

## Node roles

The work ran on several model and compute nodes. I split it that way so one credit pool couldn't stall it.

It's detailed in `knowledge/NODE-ROUTING-2026-11-30.md`:

| Node | What it did here | How |
| --- | --- | --- |
| Muse Ember (`muse-ember-1.0`) | Dialogue and pattern drafts, enemy and pedestrian copy, vision critique of sprites and screenshots | `tools/meta_client.py`, plain text numbered lists (JSON requests failed; its English is stiff, so a person or Claude chooses and edits) |
| Muse Image (`muse-image-1.0`) | Concept art for sprites | `tools/meta_client.py` image calls, then our quantiser |
| Gemini | An independent second opinion on text and design | `tools/ai_client.py` with `PP_AI_BACKEND=gemini`; it timed out, returned 503 or (on 2026-12-01) a quota error 429 on many attempts, so several lane reviews were never obtained |
| Kaggle | GPU notebooks for batch image candidates and segmentation | `tools/kaggle_r7.py`, `tools/kaggle/`; no log I read records a Kaggle run inside the Ember window, so treat its role there as available but unproven |
| Pine (cloud Linux sandbox) | The Python test suite, sharded | `tools/run_tests.py` drives it through a `pine_offload.py` that lives in the author's workspace, not in this repo |
| Claude | Coordinator: plans, reviews, integrates and writes what Ember cannot | |
| Hermes | A set of cheap worker agents the project used earlier; unavailable now (out of credits), so the Claude subagents did that work | |

Here's how I route work:

* Ember drafts first.
* Pine runs the tests.
* Muse Image or Kaggle batches the art.
* Gemini gives a second opinion, with short prompts.
* Every node call is logged in `knowledge/polish_*_log_*.md`.

## How it was tested

- **Unit and data tests (pytest).** The suite is under `tests/`. It's configured by `pytest.ini`. It defines four markers: `windows_only`, `host_png_bytes`, `needs_git_checkout` and `monorepo`.

- A marker skips a test with a stated reason when the host cannot run it. Most game tests read the GML source and the JSON data. The engine can't be run headless.

- **Latest full runs.** On 2026-12-09, my local suite had 3375 passed and 4 failed in 18 minutes. Three of the failures are known baselines (`test_counterpoint_z3`, `test_meta_client` and `test_osm_to_map`) and one is the `test_ai_bridge` selftest, which passes when run on its own. Pine's run the same day had 3194 passed and 2 failed, in 3 shards in all.

- On 2026-12-08, an audit in a clean worktree (`a7b7f4ce`, after the fourth party member landed) had 2920 passed and 73 failed. The last test repair landed after that run. The suite is not recorded as green.

- The 2026-11-30 Pine run is kept for comparison: 2883 passed and 77 failed.

- **`tools/check_data.py`.** It runs schema, range and reference checks over every data file. It also simulates every bullet pattern with the engine's own rules: the 900 step cap, the 24 pixel spawn exclusion and the declared hazard count. It passed on this tree when this README was written (`check_data: all files pass`).

- **Scripted playtests.** These scripts drive the real game window with key presses and screenshots. They are `tools/play_quay_demo.py` (title, Continue slot 1, FIGHT a rat to the kill), `tools/play_quay_demo_calm.py` (loads a seeded save through `PP_LOAD_SLOT` and shows the calm quay with pedestrians and police), `tools/play_quay_ped.py` (walk to a pedestrian and fight it), `tools/play_quay_dealer.py` (talk to the dealer, open the shop) and `tools/play_encounter_walk.py`.

- They need Windows, a built game and the idle gate. I didn't re-run them for this README.

- **Real bugs these caught** (from my notes). The police spawn code read `map.width` when the real field is `map.w`. This crashed on the first kill on the quay. `play_quay_demo.py` found it before it was fixed in source and rebuilt.

- The six once-only side fights never started because they were `battle` triggers that fire only on CONFIRM. `play_encounter_walk.py` found them. They were fixed by making them walkable markers (`knowledge/ENCOUNTERS-PROGRESS-2026-11-28.md`).

- A user report that Percy was missing from the party after Continue was traced to a save never being written before the credits. It was checked by a headless roster simulation. Scripted play didn't check it.

- Muse Ember vision also flagged HUD clipping and an unaffordable shop in screenshots (`knowledge/polish_ember_log_playtest2.md`). Those were not triaged.



## Known failing tests and unverified areas

Honest status as of 2026-12-09.

**Failing.**

The last clean worktree run was 2026-12-08, `a7b7f4ce`. It had 73 failures out of 2993 tests.

Round 11 added Percy as a fourth party member. It also added a folder of 50 bullet sprites. About 81 tests still expected the old three-member roster.

The 2026-12-08 repair commits fixed the party tests and the palette tests. They also fixed the arrival map tests and one calm world test.

The audit after that said 35 of the 36 remaining failing files were already red before the repair. I haven't checked the rest one by one.

In my notes, I list these as known and older than the lanes above:

- weapon sprite tests: `test_final_battle`, `test_demo_overlay`, `test_scene_palette_set`, `test_scene_palettes`
- `test_map_style`
- `test_event_audio_map`
- `test_storm_wind`
- `test_bake_meta`

`test_bake_meta` fails because the baked Meta answers lack rows for newly added reachable cards. It needs a live key bake.

Three tests are known baseline failures on my machine: `test_counterpoint_z3`, `test_meta_client` and `test_osm_to_map`. Each passes alone with the right environment.

**Not yet played by the project owner.**

Most of the newest systems are in a build, according to my notes. I haven't played them through yet.

- the kirin and hit sounds in a real fighting session (the scripted boss driver is muted and does not fight)
- the Percy boss intro grounding (whether his feet look right)
- the ring gun, police heat and the calm quay
- the picker and save stars, result box paging and the Sky Splitter unlock

I didn't get Gemini reviews for several lanes. I don't have a record of a full Windows build after the latest data changes.

My open design items include the Konrad post-boss unlock flag. Percy still drops Tide Step as a reward. I still need to wire the remaining Percy sound effects.

## Build and run

It's Windows only. You need GameMaker LTS2026 installed and signed in once. I use runtime 2026.0.0.23.

Command line builds need the IDE's licence. See `knowledge/igor-cli.md` for details.

```sh
python -m venv .venv
.venv\Scripts\python -m pip install -r tools\requirements.txt
python tools/check_data.py
powershell -NoProfile -ExecutionPolicy Bypass -File tools/run.ps1
```

`tools/run.ps1` checks the data. It regenerates the project files and builds with Igor. It then launches the game.

Use these flags to change that flow:

- `-Compile` builds only
- `-SkipChecks` skips the Python gates
- `-NoBridge` does not start the TALK bridge

Exit codes are 0 built, 1 a check failed, 2 GameMaker or the licence is missing, and 3 Igor failed. A WebAssembly build is `tools/build_web.py`. See `knowledge/WEB-BUILD.md`.

Offline play needs no key. Set `PP_AI_BACKEND=mock` for the tooling. Set `PP_AI_MODE=replay` so TALK serves recorded answers from `data/ai_cache`.

Live calls read keys from environment variables. Use `MODEL_API_KEY` or `META_API_KEY` for Meta, and `GEMINI_API_KEY` for Gemini. Never put a key in a file.

Regenerate generated data with the lane scripts.

First, I ran `python tools/gen_percy_patterns.py`. Then I ran `python tools/sync_data.py`.

For tests, run `python -m pytest tests -q`. It's the suite. Or run `python tools/run_tests.py` to use Pine.

## Layout

* `game/` is the GameMaker project. It includes `PrimordialParadox.yyp`, 33 script folders under `scripts/`, 4 objects, 4 rooms, and a datafiles folder generated from `data/`.
* `data/` holds the game data as JSON. It includes enemies, encounters, dialogue, items, powers, patterns, maps, flags, project settings, credits, and recorded AI answers.
* `tools/` is the Python tooling. It includes the generators, validators, and playtest drivers named above.
* `tests/` is the pytest suite.
* `knowledge/` holds design notes, audits, and the per lane Muse Ember logs under `polish_ember_log_*.md`.
* `specs/` and `docs/` hold specifications and longer write ups, for example `docs/AI-BRIDGE.md`.
* `output/` and `build/` are generated. They're not in git.

## Credits and licences

It's MIT licensed. The terms are in `LICENSE` at the root. I made it for the Meta Global AI Developer Hackathon 2026.

I've listed the other credits below.

- Press Start 2P (SIL Open Font Licence 1.1, in `knowledge/licences/`)
- map data (c) OpenStreetMap contributors under ODbL 1.0
- GameMaker LTS2026 by YoYo Games

The in game credits roll lives in `data/credits.json`.

## Generated gate results (main repo only)

The block below comes from `python tools/readme_badges.py --write`. The tool checks it with `--verify`.

It was generated on an earlier tree. It can lag behind the text above. To refresh it, re-run the tool.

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

<!-- readme-author: muse-ember-1.1 body-sha256: f2ae9d01a8ec3fc47868e2c5f76d489f27d76aae80241272dd9f0c4403fa82a7 -->
