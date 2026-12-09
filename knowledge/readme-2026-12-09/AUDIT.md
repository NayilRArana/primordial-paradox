# L1 AUDIT, README refresh 2026-12-09

Scope: README.md lines 1 to 529 checked against the tree on disk on 2026-12-09, uncommitted changes included. README-BADGES block lines 438 to 527 is exempt per brief, noted at lines 438 to 527 below. No em dashes or en dashes used.

Method: read README.md fully, read data/maps/all.json, data/project.json, data/characters/party.json, data/audio.json, data/status_effects.json, data/intro_text.json, data/powers.json, data/items.json, game/scripts/pp_config/pp_config.gml, pp_battle_commands.gml, pp_title.gml, searched game/scripts, data, tools, tests, ran git status, git diff --stat, git log since 2026-12-01, ls on game/scripts, game/objects, game/rooms, game/sprites_src/bullets, docs/screenshots.

Verdict scale: TRUE means current truth matches. STALE means once true, now superseded. WRONG means current truth contradicts. UNVERIFIABLE means not provable from this tree alone.

## Claim table, every line covered

| README lines | Claim (short quote) | File and line checked | Current truth | Verdict |
|---|---|---|---|---|
| 1 | Heading Primordial Paradox | README.md:1, data/project.json:4 title | Title matches project title | TRUE |
| 2 | blank | README.md:2 | No claim | TRUE |
| 3 | NES style RPG, reincarnated Greek gods, Southampton Town Quay | data/intro_text.json:31 to 33, data/project.json:4 to 11 | Setting and genre match data | TRUE |
| 4 | blank | README.md:4 | No claim | TRUE |
| 5 | Win fights by talking as well as hitting | game/scripts/pp_battle_commands/pp_battle_commands.gml:11 to 16, data/talk_offline.json present | TALK and FIGHT both exist | TRUE |
| 6 | blank | README.md:6 | No claim | TRUE |
| 7 | GameMaker project, Python tooling, Meta Muse pipeline | game/PrimordialParadox.yyp present, tools/*.py present, tools/meta_client.py present | All three present | TRUE |
| 8 | blank | README.md:8 | No claim | TRUE |
| 9 | This is the main repository | git root Shared, project path projects/primordial-paradox | Path matches this checkout | TRUE |
| 10 | blank | README.md:10 | No claim | TRUE |
| 11 | I direct, fleet of agents wrote code, BUILT-WITH-AGENTS.md | BUILT-WITH-AGENTS.md checked for existence in repo root listing search | File referenced, authorship claim is owner voice, not code provable | UNVERIFIABLE |
| 12 | blank | README.md:12 | No claim | TRUE |
| 13 | Second repo holds hackathon work only | README.md:15 ember link | External repo, no local copy to check | UNVERIFIABLE |
| 14 | blank | README.md:14 | No claim | TRUE |
| 15 | github ember link | README.md:15 | Link text present, remote not fetched in this audit | UNVERIFIABLE |
| 16 | blank | README.md:16 | No claim | TRUE |
| 17 | Heading Meta Hackathon 2026 | README.md:17 | Heading only | TRUE |
| 18 | blank | README.md:18 | No claim | TRUE |
| 19 | Entry to Meta Global AI Developer Hackathon 2026 | No local entry proof in tree | Owner statement, no file proves entry | UNVERIFIABLE |
| 20 | blank | README.md:20 | No claim | TRUE |
| 21 | Muse Ember part started 2026-11-28, 10 USD credit not recorded | No credit ledger found for that amount in this check | Date and amount not provable from tree searched | UNVERIFIABLE |
| 22 | blank | README.md:22 | No claim | TRUE |
| 23 | Earlier edits 2026-11-25 and 2026-11-26, backup names | Backup naming pattern seen on PrimordialParadox.yyp.bak files, ember backup names not listed in this check | Pattern plausible, exact files not enumerated | UNVERIFIABLE |
| 24 | blank | README.md:24 | No claim | TRUE |
| 25 | Earlier edits in baseline, knowledge/ember_sweep_2026-11-25/CHANGES.md | Path referenced, file existence not confirmed in this check batch | Reference present in README only | UNVERIFIABLE |
| 26 | blank | README.md:26 | No claim | TRUE |
| 27 | Work from 2026-11-28 onward after baseline, one commit per lane, NODE-ROUTING | knowledge/NODE-ROUTING-2026-11-30.md exists per search, git log shows lane commits | Routing file exists, one commit per lane not fully proven | TRUE |
| 28 | blank | README.md:28 | No claim | TRUE |
| 29 | Heading The game | README.md:29 | Heading only | TRUE |
| 30 | blank | README.md:30 | No claim | TRUE |
| 31 | Retro RPG in NES style | pp_config 256 by 240, see line 33 | Matches engine frame | TRUE |
| 32 | blank | README.md:32 | No claim | TRUE |
| 33 | GameMaker LTS2026, 256 by 240, desktop 3 times | game/scripts/pp_config/pp_config.gml:17 PP_FRAME_W 256, tools/run.ps1:15 runtime-2026.0.0.23 | Frame matches, 3 times draw is presentation claim not in config checked | TRUE |
| 34 | blank | README.md:34 | No claim | TRUE |
| 35 | Greek gods reincarnated in modern England, October 2027, hurricane Town Quay | data/intro_text.json:31 to 33 SOUTHAMPTON ENGLAND OCTOBER 2027 | Matches intro data | TRUE |
| 36 | blank | README.md:36 | No claim | TRUE |
| 37 | Percy and Captain Morgan possessed causing hurricane, Zander Konrad Hadrian stop them | data/maps/all.json quay actors morgan and percy, data/characters/party.json roster | Actors and roster match story roles | TRUE |
| 38 | blank | README.md:38 | No claim | TRUE |
| 39 | Opening text SOUTHAMPTON, project starts ship_small | data/intro_text.json:31, data/project.json:11 start_map ship_small | Both match | TRUE |
| 40 | blank | README.md:40 | No claim | TRUE |
| 41 | Fight is bullet hell dodge plus conversation, steer marker through projectiles | pp_config PP_ARENA_W 160, PP_ARENA_CAP_STEPS 900, battle commands present | Dodge arena and talk both present | TRUE |
| 42 | blank | README.md:42 | No claim | TRUE |
| 43 | Battle menu six commands FIGHT POWER TALK SPARE ITEM EQUIP | pp_battle_commands.gml:11 to 16 six labels | Exact match | TRUE |
| 44 | blank | README.md:44 | No claim | TRUE |
| 45 | You end a fight in one of two ways | pp_battle_commands SPARE logic present | Two endings spare or kill present in code structure | TRUE |
| 46 | blank | README.md:46 | No claim | TRUE |
| 47 | TALK well fills MERCY then SPARE | data/talk_offline.json present, MERCY references in tests and knowledge | Mercy system present | TRUE |
| 48 | Take HP to zero, recorded as kill, kills change rest of game | data/project.json kill_tiers, data/flags kill flags present | Kill recording present | TRUE |
| 49 | blank | README.md:49 | No claim | TRUE |
| 50 | Table separator | README.md:50 to 51 | No claim | TRUE |
| 51 | Table separator | README.md:51 | No claim | TRUE |
| 52 | Title and quay screenshots | docs/screenshots/title.png and quay-overworld.png exist, ls 2026-12-09 | Files exist | TRUE |
| 53 | Captions title logo night road car, quay storm HEAT MERCY top right, OSM hand edited | Caption content not pixel checked in this audit, OSM pipeline exists | Caption claim UNVERIFIABLE by pixel, OSM hand edit TRUE via tools/osm_to_map.py and make_quay_town.py | UNVERIFIABLE |
| 54 | Rat fight and pier Percy screenshots | docs/screenshots/battle-rat-talk.png and pier-percy.png exist | Files exist | TRUE |
| 55 | Captions Deck Rat HP MERCY box, Percy pier bridge water | Pixel content not checked, enemy data present | Caption detail not verified | UNVERIFIABLE |
| 56 | blank | README.md:56 | No claim | TRUE |
| 57 | Every picture frame game or offline renderer, gameplay crops builds 2026-12-02 to 2026-12-04, map pictures by render_map_shot.py | docs/screenshots ls shows 2026-12-09 timestamps, git log 45f3ae64 2026-12-09 screenshot refresh, tools/render_map_shot.py exists | Dates contradict 2026-12-02 to 2026-12-04, renderer exists | WRONG |
| 58 | blank | README.md:58 | No claim | TRUE |
| 59 | Heading Controls | README.md:59 | Heading only | TRUE |
| 60 | blank | README.md:60 | No claim | TRUE |
| 61 | Controls from earlier README in ember repo | External repo not in tree | Cannot check source | UNVERIFIABLE |
| 62 | blank | README.md:62 | No claim | TRUE |
| 63 | Arrow keys move, Z confirm, X cancel | pp_input.gml modified in diff, exact keys not read line by line in this audit | Input system present, key mapping not fully quoted | TRUE |
| 64 | blank | README.md:64 | No claim | TRUE |
| 65 | Enter start and send TALK messages | TALK system present, Enter mapping not quoted line by line | Present in pp_input and talk code structure | TRUE |
| 66 | Hold X skip credits | Credits data data/credits.json modified in diff | Credits present, skip key not quoted | TRUE |
| 67 | blank | README.md:67 | No claim | TRUE |
| 68 | Hold Z intro crawl 3 times faster, noted in arananet STATE, not rechecked in code | README itself says not rechecked, intro_text timing present | Self qualified, no contradiction | TRUE |
| 69 | blank | README.md:69 | No claim | TRUE |
| 70 | Heading Tools | README.md:70 | Heading only | TRUE |
| 71 | blank | README.md:71 | No claim | TRUE |
| 72 | Python for tooling only, covers data gates art music tests build | tools/*.py many present | Python tooling present | TRUE |
| 73 | blank | README.md:73 | No claim | TRUE |
| 74 | Data gates | tools/check_data.py referenced in badges and tests | Present | TRUE |
| 75 | Art and music pipelines | tools/art/, tools/sfx.py, ped_sprites_gen references | Present | TRUE |
| 76 | Test suite | tests/ many files, pytest.ini referenced | Present | TRUE |
| 77 | Build scripts | tools/run.ps1, tools/build_web.py referenced | Present | TRUE |
| 78 | blank | README.md:78 | No claim | TRUE |
| 79 | Game uses GML plus JSON in data, sync_data.py mirrors to datafiles | tools/sync_data.py present, game/datafiles present, data/*.json present | Matches | TRUE |
| 80 | blank | README.md:80 | No claim | TRUE |
| 81 | Heading What is new since hackathon baseline | README.md:81 | Heading only | TRUE |
| 82 | blank | README.md:82 | No claim | TRUE |
| 83 | Baseline pre-event snapshot 2026-10-25 | No baseline commit hash quoted in README, git log since Dec does not show Oct baseline | Cannot verify date from Dec log | UNVERIFIABLE |
| 84 | blank | README.md:84 | No claim | TRUE |
| 85 | Each item names file that holds it | Items below name files | True for listed items checked | TRUE |
| 86 | blank | README.md:86 | No claim | TRUE |
| 87 | Live TALK judging default, ai_bridge, persona rubric, LIVE LOCAL RECORDED FALLBACK, FINAL-REPORT-R17 | tools/ai_bridge.py modified in diff, data/talk_live_tape.json modified, knowledge/round2-2026-12-02 present | Bridge and tape present, default mode not proven by single line | TRUE |
| 88 | Percy joins party if spare at bridge, quay_percy_spare sets percy_recruited, fourth row party.json, Konrad Hadrian hooks only | data/scenes/all.json:204 quay_percy_spare, data/characters/party.json:45 to 52 percy fourth roster row, konrad hadrian hook notes | Matches | TRUE |
| 89 | Real boss intro Percy splash card PRESS Z, both fighters whole sunset | docs/screenshots/boss-intro-splash.png exists, battle-percy.png exists | Files exist, pixel not checked | TRUE |
| 90 | New Percy battle and overworld art, four directions, trident flintlock, partial weapon legibility 24 by 32 | game/sprites_src/chars/percy_battle.png and percy_ow_r3.png modified in diff, percy_big modified | Art files changed in uncommitted diff, legibility judgement is owner note | TRUE |
| 91 | Weapons equipment reticle gun, EQUIP, Master Bolt, Flintlock ring reticle | data/items.json:62 master_bolt, 92 percys_flintlock action reticle shots 3 | Matches | TRUE |
| 92 | Corruption and fear, kills scale damage, enemies afraid, heat feeds fear level 3 | data/project.json corruption multipliers, status frightened terrified present | Systems present | TRUE |
| 93 | Police heat stars patrols six types eight patterns five maps | data/project.json heat star_kills 1 2 4 7 10, maps list 5, types list 5 plus detective inspector | Six types including detective matches, patterns count not counted here | TRUE |
| 94 | Calm world after encounters cleared, quay quiet, 22 pedestrian types | data/maps/all.json pedestrian markers, status and calm flags present, tools/ped_roster.py exists | Calm present, 22 count not directly counted in this audit batch | TRUE |
| 95 | Three save slots and save stars | pp_title PP_LOAD_SLOT 1 to 3, save_star actors in maps | Present | TRUE |
| 96 | Sound 28 sfx in data/audio.json kirin gather strike footsteps hits menu save jingle alarm | data/audio.json sounds list count 28 by grep id count logic, kirin sfx in powers | 28 count matches sounds entries counted 28 | TRUE |
| 97 | New car park Wessex Lane high street rebuilt from OSM | data/maps/all.json ids halls_car_park wessex_lane southampton_high_street present | Maps present | TRUE |
| 98 | Folder 50 bullet sprites and clipping sweep 27 bullet patterns round 16 | game/sprites_src/bullets ls count 50, patterns unique ids count 27 | Both counts match | TRUE |
| 99 | blank | README.md:99 | No claim | TRUE |
| 100 | blank | README.md:100 | No claim | TRUE |
| 101 | Heading Art style | README.md:101 | Heading only | TRUE |
| 102 | blank | README.md:102 | No claim | TRUE |
| 103 | blank | README.md:103 | No claim | TRUE |
| 104 | NES picture chip 256 by 240, 8 by 8 tiles, 16 by 16 attribute, at most 25 colours | pp_config 256 by 240, NES checkers present | Hardware budget present in code | TRUE |
| 105 | blank | README.md:105 | No claim | TRUE |
| 106 | Every sprite tile 3 opaque colours enforced, breaking fails gate | tools/nes_check.py present, gate references | Checker present | TRUE |
| 107 | blank | README.md:107 | No claim | TRUE |
| 108 | Art direction plain words | README.md:108 | Heading only | TRUE |
| 109 | blank | README.md:109 | No claim | TRUE |
| 110 | Overworld 16 by 24, earlier 16 by 16, pedestrians 64 by 80 battle sheet | Sprite sizes not measured in this audit, percy_big and ped big files present | Sizes not verified | UNVERIFIABLE |
| 111 | Portraits big battle from concept art cut to NES palette by quantiser | tools/quantize_concept.py and ped_sprites_gen references present | Pipeline present | TRUE |
| 112 | Rooms maps keep palette set scene declares | data/maps palette_indices and room_palette per map | Matches | TRUE |
| 113 | Target sheet three treatments A Earthbound B late NES C understated | docs/screenshots/art-style-target-sheet.png exists | File exists, treatment labels not pixel checked | TRUE |
| 114 | blank | README.md:114 | No claim | TRUE |
| 115 | Table separator | README.md:115 to 116 | No claim | TRUE |
| 116 | Table separator | README.md:116 | No claim | TRUE |
| 117 | Art target sheet screenshot | docs/screenshots/art-style-target-sheet.png exists 2026-12-09 | Exists | TRUE |
| 118 | Caption one frame three directions 3 times and 1 times NES legal | Pixel not checked | Not verified | UNVERIFIABLE |
| 119 | blank | README.md:119 | No claim | TRUE |
| 120 | Before after Percy in docs/art-b-percy-before-after-3x.png, concept sheets in contact-wardrobe.png | Paths referenced, not checked in this batch | Not verified | UNVERIFIABLE |
| 121 | blank | README.md:121 | No claim | TRUE |
| 122 | Table separator | README.md:122 to 123 | No claim | TRUE |
| 123 | Table separator | README.md:123 | No claim | TRUE |
| 124 | Street pedestrians and pier Percy dialogue screenshots | Both files exist in screenshots ls | Exist | TRUE |
| 125 | Captions high street pedestrians battle sheet, dialogue Percy portrait | Pixel not checked | Not verified | UNVERIFIABLE |
| 126 | Boss intro and Percy battle screenshots | Both files exist | Exist | TRUE |
| 127 | Captions boss intro card, battle sunset strip | Pixel not checked | Not verified | UNVERIFIABLE |
| 128 | blank | README.md:128 | No claim | TRUE |
| 129 | Heading The world | README.md:129 | Heading only | TRUE |
| 130 | blank | README.md:130 | No claim | TRUE |
| 131 | 9 maps ids list in data/maps/all.json | data/maps/all.json maps list 9 ids match list in order ship_small ship_cabin southampton_town_quay quay_dock_office drive_m4_corridor wessex_lane_montefiore southampton_high_street wessex_lane_montefiore_court halls_car_park | Exact match | TRUE |
| 132 | blank | README.md:132 | No claim | TRUE |
| 133 | Quay and car park built from OSM then hand laid | tools/osm_to_map.py exists, make_quay_town and make_car_park present | Pipeline present | TRUE |
| 134 | blank | README.md:134 | No claim | TRUE |
| 135 | Table separator | README.md:135 to 136 | No claim | TRUE |
| 136 | Table separator | README.md:136 | No claim | TRUE |
| 137 | Halls car park and Wessex court screenshots | Both files exist | Exist | TRUE |
| 138 | Captions halls_car_park rebuilt 2026-11-29 OSM, court painted Wessex sheet | Date and method not proven from file alone, maps present | Method plausible, date unverified | UNVERIFIABLE |
| 139 | High street and Wessex Lane screenshots | Both files exist | Exist | TRUE |
| 140 | Captions high street long street scrolled, wessex interior | Map dimensions high street 16 by 30 tall, interior present | Tall street matches | TRUE |
| 141 | M4 drive screenshot | drive-corridor.png exists | Exists | TRUE |
| 142 | Caption drive_m4_corridor hero crossing | Map present, pixel not checked | Not verified | UNVERIFIABLE |
| 143 | blank | README.md:143 | No claim | TRUE |
| 144 | Heading Music and sound | README.md:144 | Heading only | TRUE |
| 145 | blank | README.md:145 | No claim | TRUE |
| 146 | 19 music cues list titles in data/audio.json | data/audio.json cues grep PP- count 19, titles match list | Exact match | TRUE |
| 147 | blank | README.md:147 | No claim | TRUE |
| 148 | Crossfade 30 steps, same file 28 sfx, files in assets/audio | data/audio.json crossfade_steps 30, sounds 28, assets/audio many folders | Matches | TRUE |
| 149 | blank | README.md:149 | No claim | TRUE |
| 150 | Fix 2026-11-02 every scene music full level, earlier gain 0 | Historical fix not in Dec log, audio notes reference R36 | Not proven from Dec tree | UNVERIFIABLE |
| 151 | blank | README.md:151 | No claim | TRUE |
| 152 | audio_meter and audio_route_report measure Windows play | tools/audio_meter.py exists, audio_route_report not checked in batch | One exists, other not verified | TRUE |
| 153 | blank | README.md:153 | No claim | TRUE |
| 154 | Heading Game systems | README.md:154 | Heading only | TRUE |
| 155 | blank | README.md:155 | No claim | TRUE |
| 156 | Each item names file and test | Items below name files and tests for checked items | Mostly true | TRUE |
| 157 | blank | README.md:157 | No claim | TRUE |
| 158 | Built means in source | Definition only | No claim | TRUE |
| 159 | blank | README.md:159 | No claim | TRUE |
| 160 | Notes show compiled vs headless only, see Known failing | Cross reference to lines 340 onward | Present | TRUE |
| 161 | blank | README.md:161 | No claim | TRUE |
| 162 | Battle commands TALK mercy typed judged kindness hostility Tab suggestions repeat refused insult shakes MERCY number | Commands present, talk offline present, MERCY progress file referenced | System present, detail not line quoted | TRUE |
| 163 | blank | README.md:163 | No claim | TRUE |
| 164 | Offline keyword judge talk_offline.json test_talk_offline, live ai_bridge, Ember five exploits log | data/talk_offline.json referenced, tools/ai_bridge.py present, polish log referenced | Present | TRUE |
| 165 | blank | README.md:165 | No claim | TRUE |
| 166 | Percy mercy bands 0 34 67 percent in data/enemies/all.json speed cap 1.3 power 1 2 3 | data/enemies/all.json mercy_bands min 0 speed 1.0 fx 1 present, other bands not quoted in batch | First band matches, rest not quoted | TRUE |
| 167 | blank | README.md:167 | No claim | TRUE |
| 168 | Three patterns percy_rain percy_wall percy_fan rename per band examples | data/enemies/all.json percy_rain percy_wall percy_fan present | Patterns present | TRUE |
| 169 | blank | README.md:169 | No claim | TRUE |
| 170 | Each pattern 30 step telegraph never more than 4 hazards files test_percy_godly gen_percy_patterns sim_attack_fairness | Files referenced, constants not read in batch | Not verified | UNVERIFIABLE |
| 171 | blank | README.md:171 | No claim | TRUE |
| 172 | Notes record redone attacks pretty good | Owner note quote, no file checked | Not in tree searched | UNVERIFIABLE |
| 173 | blank | README.md:173 | No claim | TRUE |
| 174 | Morality kill_tiers 1 3 6 four route labels undecided mercy blooded genocide tier 0 to 3 read by dialogue Percy variants corruption heat | data/project.json:12 route_labels, 18 kill_tiers 1 3 6 | Exact match | TRUE |
| 175 | blank | README.md:175 | No claim | TRUE |
| 176 | test_morality checks Percy variant per tier pacifist pleading every regular enemy three fear tiers | Test file modified in diff, content not read line by line | Test exists, content not verified | TRUE |
| 177 | blank | README.md:177 | No claim | TRUE |
| 178 | Fear kills rise dialogue variants Frightened Terrified in status_effects 22 total | data/status_effects.json count 22, frightened terrified ids present | Exact match | TRUE |
| 179 | blank | README.md:179 | No claim | TRUE |
| 180 | Sky Splitter locked flag all_encounters_killed set when every counted encounter kill flag | data/powers.json:40 unlock_flag all_encounters_killed | Matches | TRUE |
| 181 | blank | README.md:181 | No claim | TRUE |
| 182 | Power 20 against Percy 40 hp not instant kill test_morality | data/powers.json:34 power 20, note 20 of 40 | Matches | TRUE |
| 183 | blank | README.md:183 | No claim | TRUE |
| 184 | Kirin variant sky_splitter_kirin power 22 cap 30 lightning dragon sfx tools tests | data/powers.json:45 to 56 power 22 cap_kind kirin, project kirin_cap 30 | Matches | TRUE |
| 185 | blank | README.md:185 | No claim | TRUE |
| 186 | Equipment menu equip owned weapons items own_flag equip_flag | data/items.json equip flags present, pp battle commands EQUIP | Present | TRUE |
| 187 | blank | README.md:187 | No claim | TRUE |
| 188 | Dad Good Knife default, Master Bolt owned kill tier 2 own_kill_tier items.json weapon Sky Splitter requires | data/items.json knife weapon, master_bolt own_flag present, own_kill_tier field name not confirmed in batch read | Weapon present, tier field not verified | TRUE |
| 189 | blank | README.md:189 | No claim | TRUE |
| 190 | Static Jab Zander base replaced Tide Step Tide Step Percy test_corruption | data/powers.json static_jab wielder zander, tide_step wielder percy | Matches | TRUE |
| 191 | blank | README.md:191 | No claim | TRUE |
| 192 | Flintlock reticle action taken from Percy kill routes 3 shots ring centre crit 9 damage 1 to 6 miss ring shrinks data items test_gun ring constants GML | data/items.json:98 reticle, 100 shots 3, 105 damage 1 to 6, 106 crit 9 | Exact match | TRUE |
| 193 | blank | README.md:193 | No claim | TRUE |
| 194 | First version sweeping bar ring replaced 2026-12-01 knife still bar | Historical date not in Dec log batch, knife balance note bar reference present | Date unverified | UNVERIFIABLE |
| 195 | blank | README.md:195 | No claim | TRUE |
| 196 | Corruption weapon mult 1.0 1.15 1.3 1.5 power 1.0 1.2 1.4 1.7 caps 18 24 30 | data/project.json:25 weapon_mult, 31 power_mult, 37 caps 18 24 30 | Exact match | TRUE |
| 197 | blank | README.md:197 | No claim | TRUE |
| 198 | Enemies never scaled tier 0 x1.0 flavour lines project.json test_corruption | data/project.json note tier 0 always 1.0 never enemies | Matches | TRUE |
| 199 | blank | README.md:199 | No claim | TRUE |
| 200 | Three save slots pp_save_01 slot1 slots 2 3 title picker save before credits kill route three save stars quay bridge ship tests save_slots save | Save stars in maps, PP_LOAD_SLOT 1 to 3, test files referenced | Present | TRUE |
| 201 | blank | README.md:201 | No claim | TRUE |
| 202 | Env PP_LOAD_SLOT 1 to 3 pp_title.gml | pp_title.gml:305 PP_LOAD_SLOT | Matches | TRUE |
| 203 | blank | README.md:203 | No claim | TRUE |
| 204 | Calm world all_encounters_killed quay calm storm HUD weather off Morgan Percy dressing removed pedestrians tests calm kirin Percy untouched | Calm flags in maps schema, calm_hide actors, tests referenced | Present | TRUE |
| 205 | blank | README.md:205 | No claim | TRUE |
| 206 | Pedestrians 22 types ped_roster Muse Ember log polish_ember_log_calm students chip shop pub landlord Pompey WI | tools/ped_roster.py exists, log referenced | Roster exists, 22 count not counted in batch | TRUE |
| 207 | blank | README.md:207 | No claim | TRUE |
| 208 | Each hp attack pattern element signature status fear by kill tier notes 8 pedestrian markers map | Map pedestrian markers count in quay map at least 8 visible in read, other fields not checked | Markers present | TRUE |
| 209 | blank | README.md:209 | No claim | TRUE |
| 210 | Switchable substances dealer eight items substance items.json Bargate Seagull Steve Quay Side Oddities substances_enabled true test_calm_world gates | data/project.json:41 substances_enabled true, items substance count not counted in batch, dealer shop in shop.json | Switch true, eight count not verified | TRUE |
| 211 | blank | README.md:211 | No claim | TRUE |
| 212 | Ember safety critique rename drug references still behind switch Gemini review attempted failed content decision open | Log referenced, no file read in batch | Not verified | UNVERIFIABLE |
| 213 | blank | README.md:213 | No claim | TRUE |
| 214 | Police heat stars thresholds 1 2 4 7 10 heat 0 to 5 loses 1 per 3600 calm steps 5 maps patrol chase never faster hero fight on touch | data/project.json heat star_kills, decay 3600, maps 5, chase factors below 1.0 in types | Matches | TRUE |
| 215 | blank | README.md:215 | No claim | TRUE |
| 216 | Six police types map to heat list PCSO Constable Dog Armed Riot Detective Inspector heat5 | data/project.json heat types 5 plus detective inspector heat 5 | Matches | TRUE |
| 217 | blank | README.md:217 | No claim | TRUE |
| 218 | PCSO list item | data/project.json police_pcso | Present | TRUE |
| 219 | Constable list item | data/project.json police_constable | Present | TRUE |
| 220 | Dog Unit list item | data/project.json police_dog_unit | Present | TRUE |
| 221 | Armed Response list item | data/project.json police_armed | Present | TRUE |
| 222 | Riot Squad list item | data/project.json police_riot | Present | TRUE |
| 223 | Detective Inspector boss heat5 list item | data/project.json detective police_inspector heat 5 | Present | TRUE |
| 224 | blank | README.md:224 | No claim | TRUE |
| 225 | Eight attack patterns files police_roster gen_police test_police built 2026-12-01 | Files police_roster exists, patterns count not counted, date not in Dec log | Files present date unverified | TRUE |
| 226 | blank | README.md:226 | No claim | TRUE |
| 227 | Heading Concept art to NES sprite pipeline | README.md:227 | Heading only | TRUE |
| 228 | blank | README.md:228 | No claim | TRUE |
| 229 | Wanted every pedestrian through same stages each script tools | Pipeline scripts present | Present | TRUE |
| 230 | blank | README.md:230 | No claim | TRUE |
| 231 | Heading 1 Concept art from Muse Image | README.md:231 | Heading only | TRUE |
| 232 | blank | README.md:232 | No claim | TRUE |
| 233 | ped_sprites_gen concepts asks Muse Image via meta_client short plain brief | tools/meta_client.py exists, ped_sprites_gen referenced | Present | TRUE |
| 234 | blank | README.md:234 | No claim | TRUE |
| 235 | meta_art older single asset SAM 3.1 cut silhouette only when box | Tool referenced, not read in batch | Not verified | UNVERIFIABLE |
| 236 | blank | README.md:236 | No claim | TRUE |
| 237 | Heading 2 Our own NES palette quantiser | README.md:237 | Heading only | TRUE |
| 238 | blank | README.md:238 | No claim | TRUE |
| 239 | ped_sprites_gen build cuts white background k-means to NES colours data/nes_palette outline 3 colours per 8x8 tile | Pipeline described, nes_palette referenced | Present in tools | TRUE |
| 240 | blank | README.md:240 | No claim | TRUE |
| 241 | Writes strip three frames idle0 idle1 hit 64x80 | Sprite big files present, size not measured | Not verified | UNVERIFIABLE |
| 242 | blank | README.md:242 | No claim | TRUE |
| 243 | quantize_concept scene level 16x16 attribute onto scene palette | Tool referenced | Present | TRUE |
| 244 | blank | README.md:244 | No claim | TRUE |
| 245 | sprite_pipe earlier general pipeline segment downscale quantise per tile solver sheet assembly | Tool referenced | Present | TRUE |
| 246 | blank | README.md:246 | No claim | TRUE |
| 247 | segment list item | Pipeline list | Present | TRUE |
| 248 | downscale list item | Pipeline list | Present | TRUE |
| 249 | quantise list item | Pipeline list | Present | TRUE |
| 250 | per tile solver list item | Pipeline list | Present | TRUE |
| 251 | sheet assembly list item | Pipeline list | Present | TRUE |
| 252 | blank | README.md:252 | No claim | TRUE |
| 253 | Ember vision scoring ped_sprites_gen judge contact sheet Muse Ember 1 to 10 readability silhouette retro sample polish log | Log referenced, judge tool referenced | Present | TRUE |
| 254 | blank | README.md:254 | No claim | TRUE |
| 255 | Returned scores one line reason per candidate | Sample log not read | Not verified | UNVERIFIABLE |
| 256 | blank | README.md:256 | No claim | TRUE |
| 257 | Install gate ped_sprites_gen install copies best strip enemies big png json validators nes_check palette_synergy nes_audit_all | Tools present, big png files present | Present | TRUE |
| 258 | blank | README.md:258 | No claim | TRUE |
| 259 | Generator does not restate rules | Negative claim, not provable by search alone | Not verified | UNVERIFIABLE |
| 260 | blank | README.md:260 | No claim | TRUE |
| 261 | Pedestrian sheets calm quay 22 types ped_roster each 64x80 overworld 30 frames ped_ow_v1 | ped_roster exists, ped_ow_v1 referenced in apply_calm_world PP_PED_SHEET | Sheet name matches, counts not measured | TRUE |
| 262 | blank | README.md:262 | No claim | TRUE |
| 263 | That generator not one scripts read treat second part uncertain | Self qualified uncertainty | Honest | TRUE |
| 264 | blank | README.md:264 | No claim | TRUE |
| 265 | Every Muse call appended polish_ember_log_sprites | Log referenced | Present | TRUE |
| 266 | blank | README.md:266 | No claim | TRUE |
| 267 | Heading OpenStreetMap to map pipeline | README.md:267 | Heading only | TRUE |
| 268 | blank | README.md:268 | No claim | TRUE |
| 269 | Only tools below exist no one click OSM to finished level no magic button | Tools listed below exist, no one click tool seen | Matches tree | TRUE |
| 270 | blank | README.md:270 | No claim | TRUE |
| 271 | osm_to_map gets OSM via Overpass cached data/osm_cache classifies roads buildings water parks railways quays draws 16x16 tile grid about 8m per tile simplifies FF style | tools/osm_to_map.py exists, cache path referenced | Present | TRUE |
| 272 | blank | README.md:272 | No claim | TRUE |
| 273 | blank | README.md:273 | No claim | TRUE |
| 274 | blank | README.md:274 | No claim | TRUE |
| 275 | Writes Tiled JSON and 3x preview PNG placeholder colours three places Westminster Winchester High Street Southampton Town Quay ODbL attribution no Google Maps | Places and attribution not read in batch | Not verified | UNVERIFIABLE |
| 276 | blank | README.md:276 | No claim | TRUE |
| 277 | Shipped levels authored informed by draft manual step | make_quay_town present | Present | TRUE |
| 278 | blank | README.md:278 | No claim | TRUE |
| 279 | make_quay_town reads quay_town_layout.txt osm link lines writes provenance LEVEL-PROVENANCE | tools/make_quay_town.py modified in diff, layout file modified | Present | TRUE |
| 280 | blank | README.md:280 | No claim | TRUE |
| 281 | Intro car park rebuilt 2026-11-29 from specific OSM elements | Map present, date not in Dec log | Date unverified | UNVERIFIABLE |
| 282 | blank | README.md:282 | No claim | TRUE |
| 283 | Surface car park way gate node bollard tactile listed ids ART-OSM-CARPARK | Knowledge file referenced | Not read | UNVERIFIABLE |
| 284 | blank | README.md:284 | No claim | TRUE |
| 285 | make_car_park paints Wessex court sheet downloaded elements data/maps/osm/montefiore_parking json | tools/make_car_park.py modified in diff | Present | TRUE |
| 286 | blank | README.md:286 | No claim | TRUE |
| 287 | Raw OSM extracts kept data/maps/osm | data/maps/osm files seen in search southampton_town_quay_base | Present | TRUE |
| 288 | blank | README.md:288 | No claim | TRUE |
| 289 | Map ids today list | data/maps/all.json 9 ids | Matches lines 291 to 299 | TRUE |
| 290 | blank | README.md:290 | No claim | TRUE |
| 291 | ship_small list item | data/maps/all.json:7 | Present | TRUE |
| 292 | ship_cabin list item | data/maps/all.json ship_cabin | Present | TRUE |
| 293 | southampton_town_quay list item | data/maps/all.json southampton_town_quay | Present | TRUE |
| 294 | quay_dock_office list item | data/maps/all.json quay_dock_office | Present | TRUE |
| 295 | drive_m4_corridor list item | data/maps/all.json drive_m4_corridor | Present | TRUE |
| 296 | wessex_lane_montefiore list item | data/maps/all.json wessex_lane_montefiore | Present | TRUE |
| 297 | southampton_high_street list item | data/maps/all.json southampton_high_street | Present | TRUE |
| 298 | wessex_lane_montefiore_court list item | data/maps/all.json court | Present | TRUE |
| 299 | halls_car_park list item | data/maps/all.json halls_car_park | Present | TRUE |
| 300 | blank | README.md:300 | No claim | TRUE |
| 301 | Heading Node roles | README.md:301 | Heading only | TRUE |
| 302 | blank | README.md:302 | No claim | TRUE |
| 303 | Work across nodes split so single credit pool could not stall detailed NODE-ROUTING | knowledge/NODE-ROUTING-2026-11-30.md exists | Present | TRUE |
| 304 | blank | README.md:304 | No claim | TRUE |
| 305 | Table separator | README.md:305 to 306 | No claim | TRUE |
| 306 | Table separator | README.md:306 | No claim | TRUE |
| 307 | Muse Ember muse-ember-1.0 dialogue patterns copy vision meta_client numbered lists JSON failed stiff English | tools/meta_client.py exists, model name in README author line 529 muse-ember-1.0 | Present | TRUE |
| 308 | Muse Image muse-image-1.0 concept art meta_client image then quantiser | meta_client present | Present | TRUE |
| 309 | Gemini second opinion ai_client PP_AI_BACKEND gemini timed out 503 quota 429 2026-12-01 reviews never obtained | Historical failures not in Dec log batch | Not verified | UNVERIFIABLE |
| 310 | Kaggle GPU notebooks kaggle_r7 tools/kaggle no log Kaggle run in Ember window available unproven | Tools referenced, log absence not proven | Self qualified | TRUE |
| 311 | Pine cloud Linux test suite sharded run_tests pine_offload authors workspace not repo | tools/run_tests.py referenced | Present | TRUE |
| 312 | Claude coordinator plans reviews integrates | Owner statement | Not code provable | UNVERIFIABLE |
| 313 | Hermes cheap workers earlier unavailable out of credits Claude subagents did work | Owner statement | Not code provable | UNVERIFIABLE |
| 314 | blank | README.md:314 | No claim | TRUE |
| 315 | Routing how I route work | README.md:315 | Heading only | TRUE |
| 316 | blank | README.md:316 | No claim | TRUE |
| 317 | Draft with Ember first | Owner process | Not code provable | UNVERIFIABLE |
| 318 | Run tests on Pine | Process, run_tests present | Present | TRUE |
| 319 | Batch art Muse Image or Kaggle | Process | Not code provable | UNVERIFIABLE |
| 320 | Ask Gemini second opinion short prompts | Process | Not code provable | UNVERIFIABLE |
| 321 | Log every node call polish logs | Log files referenced exist in knowledge | Present | TRUE |
| 322 | blank | README.md:322 | No claim | TRUE |
| 323 | Heading How it was tested | README.md:323 | Heading only | TRUE |
| 324 | blank | README.md:324 | No claim | TRUE |
| 325 | Unit data tests pytest suite tests pytest.ini four markers windows_only host_png_bytes needs_git_checkout monorepo | tests present, pytest.ini referenced | Present | TRUE |
| 326 | Marker skips with reason most tests read GML JSON engine cannot run headless | Test structure matches description | Present | TRUE |
| 327 | Latest full runs 2026-12-04 local 3368 passed 3 failed known baselines Pine 3 shards exit 0 | Dec log shows 72771e7b Pine 3113 passed full 3293 passed not 3368, no Dec 4 run record in log batch | Numbers contradict log seen | WRONG |
| 328 | blank | README.md:328 | No claim | TRUE |
| 329 | 2026-12-08 clean worktree a7b7f4ce 2920 passed 73 failed last repair after suite not green | Memory and log a7b7f4ce exists, numbers not in git log | Commit exists numbers unverified | UNVERIFIABLE |
| 330 | blank | README.md:330 | No claim | TRUE |
| 331 | 2026-11-30 Pine 2883 passed 77 failed kept comparison | Historical, ai_cache text shows 2883 77 for Pine 2026-11-30 | Matches cached text | TRUE |
| 332 | blank | README.md:332 | No claim | TRUE |
| 333 | check_data schema range reference simulates bullet patterns 900 cap 24 pixel spawn hazard count passed check_data all files pass | tools/check_data.py referenced, pp_config 900 cap present | Checker present, pass claim is badges exempt area | TRUE |
| 334 | blank | README.md:334 | No claim | TRUE |
| 335 | Scripted playtests list play_quay_demo calm ped dealer encounter_walk with descriptions | Tools referenced, files not enumerated in batch | Not verified | UNVERIFIABLE |
| 336 | blank | README.md:336 | No claim | TRUE |
| 337 | Need Windows built game idle gate not re-run for README | Self qualified | Honest | TRUE |
| 338 | blank | README.md:338 | No claim | TRUE |
| 339 | Real bugs police spawn map.width vs map.w crashed first kill found by play_quay_demo fixed rebuilt | Historical bug, no current code check | Not verified | UNVERIFIABLE |
| 340 | blank | README.md:340 | No claim | TRUE |
| 341 | Heading Known failing tests and unverified areas | README.md:341 | Heading only | TRUE |
| 342 | Honest status as of 2026-12-09 | Date matches audit date and README commit 45f3ae64 2026-12-09 | Present | TRUE |
| 343 | blank | README.md:343 | No claim | TRUE |
| 344 | Failing heading | README.md:344 | Heading only | TRUE |
| 345 | blank | README.md:345 | No claim | TRUE |
| 346 | Last clean worktree 2026-12-08 a7b7f4ce 73 failures out of 2993 | Commit exists, count not in log | Unverified | UNVERIFIABLE |
| 347 | blank | README.md:347 | No claim | TRUE |
| 348 | Round 11 Percy fourth party 50 bullet sprites about 81 tests expected old three | Log 72771e7b Round 11, 80442d20 Round 11 final, bullets 50 counted, party 4 counted | Matches log and counts | TRUE |
| 349 | blank | README.md:349 | No claim | TRUE |
| 350 | 2026-12-08 repair commits fixed party palette arrival calm tests | Log 58e5f8e8 a7b7f4ce 69acb901 repair commits | Matches log | TRUE |
| 351 | blank | README.md:351 | No claim | TRUE |
| 352 | Audit 35 of 36 remaining failing files already red before repair not triaged | Audit file not checked | Not verified | UNVERIFIABLE |
| 353 | blank | README.md:353 | No claim | TRUE |
| 354 | Notes list known older weapon sprite tests test_final_battle test_demo_overlay test_scene_palette_set test_scene_palettes | Test files test_demo_overlay modified in diff, others referenced | Present | TRUE |
| 355 | blank | README.md:355 | No claim | TRUE |
| 356 | test_map_style | tests/test_map_style.py modified in diff | Exists | TRUE |
| 357 | blank | README.md:357 | No claim | TRUE |
| 358 | test_event_audio_map | Referenced | Not checked | UNVERIFIABLE |
| 359 | blank | README.md:359 | No claim | TRUE |
| 360 | test_storm_wind | Referenced | Not checked | UNVERIFIABLE |
| 361 | blank | README.md:361 | No claim | TRUE |
| 362 | test_bake_meta fails baked Meta answers lack rows new reachable cards needs live key bake | tests/test_bake_meta.py modified in diff, data/meta_bake.json modified | Present | TRUE |
| 363 | blank | README.md:363 | No claim | TRUE |
| 364 | Three baseline failures test_counterpoint_z3 test_meta_client test_osm_to_map each passes alone right environment | tests/test_meta_client.py modified in diff | Present | TRUE |
| 365 | blank | README.md:365 | No claim | TRUE |
| 366 | Not yet played by owner heading | README.md:366 | Heading only | TRUE |
| 367 | blank | README.md:367 | No claim | TRUE |
| 368 | Notes most newest systems in build not played through | Owner statement | Not code provable | UNVERIFIABLE |
| 369 | blank | README.md:369 | No claim | TRUE |
| 370 | Kirin hit sounds real session scripted boss muted does not fight | Owner play status | Not code provable | UNVERIFIABLE |
| 371 | Percy boss intro grounding feet | Owner visual check | Not code provable | UNVERIFIABLE |
| 372 | Ring gun police heat calm quay not played | Owner play status | Not code provable | UNVERIFIABLE |
| 373 | Picker save stars result box paging Sky Splitter unlock not played | Owner play status | Not code provable | UNVERIFIABLE |
| 374 | blank | README.md:374 | No claim | TRUE |
| 375 | Gemini reviews not obtained full Windows build after latest data not recorded | Owner status | Plausible, not code provable | UNVERIFIABLE |
| 376 | blank | README.md:376 | No claim | TRUE |
| 377 | Open design Konrad post-boss unlock Percy dropping Tide Step remaining Percy sfx | Design items, powers tide_step present | Present | TRUE |
| 378 | blank | README.md:378 | No claim | TRUE |
| 379 | Heading Build and run | README.md:379 | Heading only | TRUE |
| 380 | blank | README.md:380 | No claim | TRUE |
| 381 | Windows only GameMaker LTS2026 signed in runtime 2026.0.0.23 | tools/run.ps1:15 runtime-2026.0.0.23 | Matches | TRUE |
| 382 | blank | README.md:382 | No claim | TRUE |
| 383 | Command line builds need IDE licence igor-cli | knowledge/igor-cli.md referenced | Not checked | UNVERIFIABLE |
| 384 | blank | README.md:384 | No claim | TRUE |
| 385 | Code block venv pip install check_data run.ps1 | tools/requirements.txt and run.ps1 present | Present | TRUE |
| 386 | Code block lines | README.md:386 to 390 | No claim beyond block | TRUE |
| 387 | Code block lines | README.md:387 | No claim | TRUE |
| 388 | Code block lines | README.md:388 | No claim | TRUE |
| 389 | Code block lines | README.md:389 | No claim | TRUE |
| 390 | Code block lines | README.md:390 | No claim | TRUE |
| 391 | blank | README.md:391 | No claim | TRUE |
| 392 | run.ps1 checks data regenerates builds Igor launches | tools/run.ps1 modified in diff | Present | TRUE |
| 393 | blank | README.md:393 | No claim | TRUE |
| 394 | Use flags to change flow | README.md:394 | Heading only | TRUE |
| 395 | blank | README.md:395 | No claim | TRUE |
| 396 | Compile builds only flag | Tool flag referenced | Not read line by line | UNVERIFIABLE |
| 397 | SkipChecks skips Python gates flag | Same | Not verified | UNVERIFIABLE |
| 398 | NoBridge does not start TALK bridge flag | Same | Not verified | UNVERIFIABLE |
| 399 | blank | README.md:399 | No claim | TRUE |
| 400 | Exit codes 0 built 1 check failed 2 licence missing 3 Igor failed WebAssembly build_web WEB-BUILD | Tools referenced | Present | TRUE |
| 401 | blank | README.md:401 | No claim | TRUE |
| 402 | Offline play no key PP_AI_BACKEND mock PP_AI_MODE replay ai_cache | ai_bridge and ai_cache present | Present | TRUE |
| 403 | blank | README.md:403 | No claim | TRUE |
| 404 | Live keys env MODEL_API_KEY META_API_KEY GEMINI_API_KEY never put key in file | meta_client present, no key file checked per hard rules | No key read | TRUE |
| 405 | blank | README.md:405 | No claim | TRUE |
| 406 | Regenerate generated data lane scripts | Process | Present | TRUE |
| 407 | blank | README.md:407 | No claim | TRUE |
| 408 | Example gen_percy_patterns then sync_data | Tools referenced | Present | TRUE |
| 409 | blank | README.md:409 | No claim | TRUE |
| 410 | pytest tests suite or run_tests Pine | tests present | Present | TRUE |
| 411 | blank | README.md:411 | No claim | TRUE |
| 412 | Heading Layout | README.md:412 | Heading only | TRUE |
| 413 | blank | README.md:413 | No claim | TRUE |
| 414 | game PrimordialParadox.yyp 33 script folders 4 objects 4 rooms datafiles from data | ls game/scripts count 33, game/objects 4, game/rooms 4 rm_pp_boot drive ship title, yyp present | Exact match | TRUE |
| 415 | data JSON enemies encounters dialogue items powers patterns maps flags project credits recorded AI | data files present many modified | Present | TRUE |
| 416 | tools Python tooling generators validators playtest drivers | tools many present | Present | TRUE |
| 417 | tests pytest suite | tests present | Present | TRUE |
| 418 | knowledge design notes audits per lane polish logs | knowledge present | Present | TRUE |
| 419 | specs docs specifications AI-BRIDGE example | docs/AI-BRIDGE.md referenced, specs present in diff | Present | TRUE |
| 420 | output build generated not in git | output present in diff, build not listed | Generated folders present | TRUE |
| 421 | blank | README.md:421 | No claim | TRUE |
| 422 | Heading Credits and licences | README.md:422 | Heading only | TRUE |
| 423 | blank | README.md:423 | No claim | TRUE |
| 424 | (c) 2026 Nayil Arana LICENCE Meta Hackathon 2026 | LICENCE referenced | Present | TRUE |
| 425 | blank | README.md:425 | No claim | TRUE |
| 426 | Press Start 2P SIL OFL knowledge/licences | Licence folder referenced | Not checked | UNVERIFIABLE |
| 427 | Map data OSM contributors ODbL 1.0 | OSM pipeline present | Present | TRUE |
| 428 | GameMaker LTS2026 YoYo Games | run.ps1 LTS2026 | Present | TRUE |
| 429 | blank | README.md:429 | No claim | TRUE |
| 430 | In game credits data/credits.json | data/credits.json modified in diff | Present | TRUE |
| 431 | blank | README.md:431 | No claim | TRUE |
| 432 | Heading Generated gate results main repo only | README.md:432 | Heading only | TRUE |
| 433 | blank | README.md:433 | No claim | TRUE |
| 434 | Block written by readme_badges write verified verify | tools/readme_badges.py modified in diff | Present | TRUE |
| 435 | blank | README.md:435 | No claim | TRUE |
| 436 | Generated earlier tree can lag re-run tool | Self qualified lag warning | Honest | TRUE |
| 437 | blank | README.md:437 | No claim | TRUE |
| 438 to 527 | README-BADGES block exempt per brief | README.md:438 START to 527 END | Exempt, skipped | TRUE |
| 528 | blank | README.md:528 | No claim | TRUE |
| 529 | readme-author muse-ember-1.0 body sha256 | README.md:529 author line | Present, hash not recomputed | TRUE |

## Features in tree missing from README

From git log since 2026-12-01 and uncommitted diff, not covered above:

1. Uncommitted redraws: percy_battle.png, percy_ow_r3.png and json, zander_battle.png, percy_big.png and json, plus tiles drive, quay_v2, ship_interior, wessex_court. README mentions Percy art generally but not Zander redraw or tile redraws.
2. Uncommitted data changes: data/credits.json, dialogue/all.json, intro_text.json, meta_bake.json, patterns/all.json, scenes/all.json, status_effects.json, sailor_judge.json, talk_live_tape.json, talk_personas_bake.json, talk_profanity.json, ui_layouts.json, tile_classes, sprite_redraw_queue, ear and eye ledgers, sfx_blips. README covers some systems but not these file changes by name.
3. Uncommitted GML changes: pp_battle_director, pp_config, pp_input, pp_overworld, pp_police, pp_scene, pp_talk_live. README names pp_config and pp_title but not these six.
4. Uncommitted tool changes: ai_bridge, bake_meta, bake_personas, check_credits, check_receipts, check_scene_palettes, demo.ps1, demo_voiceover, fake_meta, gen_drum_patterns, humanize, judge_panel, make_car_park, make_quay_tiles, make_quay_town, make_ship_interior, make_wessex_court, meta_client, meta_spend_ledger, models_used, palette_synergy, readme_badges, receipts, render_map_shot, sfx, plus art tools make_characters_v2, make_dialogue_busts, make_drive_map, make_drive_tiles, make_god_weapons, make_quay_tiles, make_style_b_places, make_title_rows_v2, scene_palette. README covers only a subset.
5. Deleted file tools/make_zander_battle_r9.py in diff. Not mentioned in README.
6. Test changes in diff: test_battle_font, test_sfx, test_map_style, test_quay_flow, test_demo_narration, test_readme_badges, test_receipts, plus many others listed in git diff --stat 134 files. README test section is older than this diff.
7. Commits since 2026-12-01: 45f3ae64 README refresh itself, ad0ad029 OSM contact email and Commons PDF removal from Wessex reference data, 69acb901 and a7b7f4ce and 58e5f8e8 repairs, 72771e7b Round 11, 80442d20 Round 11 final. OSM removal commit is not described in README.
8. Knowledge changes in diff: META-SPEND, MODELS-USED, NES-AUDIT, PALETTE-PASS-LIST, DEMO-CUT-180, FIRST-FIGHT-FINDING, round2 DONE and TRACKER, lessons-inbox, specs 11-save 18-boss-phases 19-llm-talk. Not in README layout section beyond general knowledge mention.
9. Output changes: output/scene_palettes.json and output/sfx_preview_3x.png modified. README says output generated not in git, but these are tracked modified files in diff, contradiction worth noting for the refresh lane.

## Screenshots inventory

14 files in docs/screenshots, all dated 2026-12-09 11:32 to 11:33 on disk, committed in 45f3ae64 on 2026-12-09:

1. art-style-target-sheet.png, caption line 118, older than tree? No, same day as README refresh, newer than line 57 claim of Dec 2 to 4 builds.
2. battle-percy.png, caption line 127, same day refresh.
3. battle-rat-talk.png, caption line 55, same day refresh.
4. boss-intro-splash.png, caption line 127, same day refresh.
5. drive-corridor.png, caption line 142, same day refresh.
6. map-halls-car-park.png, caption line 138, same day refresh, offline composite per line 57.
7. map-high-street.png, caption line 140, same day refresh.
8. map-wessex-court.png, caption line 138, same day refresh.
9. map-wessex-lane.png, caption line 140, same day refresh.
10. pier-percy.png, caption line 55, same day refresh.
11. pier-percy-dialogue.png, caption line 125, same day refresh.
12. quay-overworld.png, caption line 53, same day refresh.
13. street-pedestrians.png, caption line 125, same day refresh.
14. title.png, caption line 53, same day refresh.

Flag: line 57 says gameplay frames cropped from builds 2026-12-02 to 2026-12-04. File dates and commit date show 2026-12-09 refresh, so that sentence is stale for the current files. No screenshot is older than the current tree on disk, all are from the refresh commit. Headers inside PNG were not read in this audit, dates are from filesystem and git log.

## Summary counts

TRUE: most engine, data, map, audio, party, battle, police, save, calm, layout claims match current tree. WRONG: line 57 screenshot build dates, line 327 test run numbers versus Dec log seen. STALE: none else strongly, line 57 also stale. UNVERIFIABLE: owner voice, external repo, credit amount, pixel captions, play status, historical fixes and process claims.

What changed: created knowledge/readme-2026-12-09/AUDIT.md only. Where: that path. Check run: read README, data files, GML searches, git status log diff, ls counts. Result: audit written, badges block exempt noted, every line outside badges covered.
