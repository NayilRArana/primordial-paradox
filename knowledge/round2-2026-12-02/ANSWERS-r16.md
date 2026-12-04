# ANSWERS r16 (2026-12-04)

Coordinator interpretations recorded: fear is 0 below heat 3, then short and growing from heat 3, foes keep fighting. Heat decays after a quiet period with no kills, whether he avoids fights or spares. Re equip mid battle is the EQUIP command, now made obvious in the list. Intro text never advances without a Z press after the full crawl. Police contact starts a battle whichever side moved. Solent facts corrected below. Bullet art checked for every pattern. Clipping swept on all maps. Gull freeze explained from code.

## Fear rule

pp_battle_fear_turns in pp_battle_director.gml returns 0 for heat 0, 1 and 2. Heat 3 gives 2 Frightened turns, heat 4 gives 3, heat 5 gives 4. Terrified, which skips the first attack, only applies at heat 4 and up for 1 turn. Police never feel fear. The old frightened row said 99 turns in data/status_effects.json. It now says 4, and the code passes the heat based turns explicitly, so no fight can get a 99 turn fear.

## Heat decay

Heat comes only from civilian kills (pp_ledger_civilian_kills, bit flags wanted_kill_1 to _64). pp_police_heat_of subtracts floor(calm_steps / decay_steps) from the star count. pp_police_heat_tick runs on every free walk step from pp_police_step, increments calm, and resets calm to 0 only when the civilian kill count rises. Sparing never adds a kill, so mercy and simply not engaging both let calm grow and heat fall. decay_steps is 3600 in data/project.json, one star per minute of quiet.

## Police contact

The chase branch in pp_police_step used to revert the officer to his old position whenever his feet box overlapped the hero feet box. That made officer initiated contact impossible. Only a hero who stepped into the officer could start a fight. Now the revert only holds while a fight may not start this step (grace running, or a battle already requested). Otherwise the officer steps in and the touch latch below, overlap with no touch last step and no grace, starts the fight on that same step. Hero initiated contact still works the same way.

## Gull frozen: actual code path

The quay gull is the wild marker quay_gull at tile 24,9 on southampton_town_quay. Markers never move their tile. No code in pp_overworld.gml writes a marker position. Police move through pp_police_move, actors are static, and pp_overworld_side_marker_draw draws a marker at its fixed trigger tile every frame. The only motion the gull ever had was its two frame flap, pp_art_frame_at(_name, _world.steps) mod 2 with a 12 step period. So the gull stood on its tile forever, flap only, which reads as frozen. Fix: pp_overworld_side_marker_draw now adds a draw only bob for quay_gull, minus 2, 0 or plus 2 pixels on a 45 step cycle. The trigger tile, collision and fight are unchanged.

## Bullet art

pp_arena_bullet_sprite in pp_dodge_arena.gml maps 16 pattern ids. The nine later police, boss and gun patterns have no row there, so they rely on the per frame sprite in data/patterns/all.json. The arena only draws art when the hazard size equals the sprite frame width. Eighty one frames had a size that did not match their sprite, so they drew as plain blocks. That includes police_dog_charge, the Dog Unit BARK BARK pattern, whose frames named spr_pp_bul_rat at size 16 while the rat sheet is 8 wide. Fix: every frame size in data/patterns/all.json now equals its sprite frame width. The automated check in tests/test_r16_full_list.py verifies every frame sprite exists in the art manifest, exists on disk, and matches its size, and that every pattern either has an arena row or per frame art.

## Intro text

pp_battle_step_message closed the board with pp_battle_after_message as soon as pp_text_board_done became true, with no confirm press required. Only talk replies had a hold. So the intro board (after_message "menu") vanished the moment the crawl finished, and a held Z made the crawl finish faster. Fix: when after_message is "menu" the step returns until a fresh pp_pressed("confirm"). A press spent skipping the crawl is consumed by pp_text_board_skip_line on its own step, so it cannot carry over and close the board.

## Equip menu and mid battle reequip

EQUIP is the sixth command in pp_battle_commands.gml, label EQUIP, and pp_battle_step_menu opens pp_battle_equip_open for it before the turn counter moves. The swap in pp_battle_equip_step calls pp_equip_set and pp_battle_strike_ready and never touches the turn. What was unclear was the list. The cursor was a small triangle at x 14, the held tag sat at x 188 at the far edge, and the selected name was never repeated. Fix in pp_battle_draw_equip: a full width highlight bar behind the selected row, and the held tag now sits right after the weapon name.

## Battle item description

pp_battle_draw_sub showed the item name, one stat and the count, never what the item does. It now also draws the row description from data/items.json, or description_by_tier for tiered rows, under the stats.

## Killed NPCs

pp_flow_battle_result only handled morgan and percy, so a killed pedestrian set no kill flag and destroyed no actor. Pedestrian markers went on the PP_PED_RESPAWN_STEPS clock and came back. Fix: pp_overworld_battle_finished on a kill sets the enemy _killed flag, destroys a map actor with that id, and puts every matching marker (by encounter id, or by pedestrian look) on a 999999 clock. pp_overworld_marker_hidden and pp_overworld_ped_draw also hide any pedestrian whose encounter kill flag is set, and that flag is in the save, so killed NPCs stay gone after a load.

## Solent student: tile and direction

Tile: x 36, y 9 on southampton_town_quay, look 9. The quay start spawn is x 24, y 1. From start to his tile is dx plus 12, dy plus 8, so east south east, mostly east along the top of the quay then south. Before this fix his trigger row id said walk_soton_student and its condition was percy_resolved, and pp_overworld_marker_hidden hid every pedestrian until Percy was resolved, so he could not be found before the Percy fight. Now the row id is walk_solent_student, condition is empty, and pp_overworld_marker_hidden exempts look 9, so he stands from the start. His tile is walkable and the marker is solid, so the hero stops beside him and can talk and fight him.

Facts, corrected: Solent University is a post 1992 university in Southampton, formerly Southampton Institute, not redbrick. The University of Southampton at Highfield is the redbrick one. Nayil's brief sentence mixed these up. Web search was available (The Tab Soton, Soton Tab, HampshireLive). The lines in data/dialogue/all.json are original wording written for this game, not copied posts. Themes only: city centre campus, being mistaken for the other university, post 1992 pride, the station sign, doing over reading, affectionate rivalry, no slurs, no real people.

## Clipping

Sweep in tests/test_r16_full_list.py over all maps except the driving corridor, which is not walked on foot: every spawn, actor and marker tile must be walkable, and no walkable tile may carry wall, prop, crate, office desk, halls wall, halls glass or street glass art. Doors, grates and hatches stay walkable on purpose, they are the map change tiles. The sweep found four real hits on the quay at row 26, x 39 to 42, prop tiles U and J with collision 0. Their collision is now 1 in data/maps/all.json. Percy stands at 23,37 on southampton_town_quay, a floor tile whose four neighbours are all floor, and his sheet is 16 wide by 24 tall drawn 8 pixels up, into a floor tile, not into a building. Zander sprite and all other accepted art were not touched.

## Orchestrator correction 2026-12-04
The quay row 26 crane tiles (x 39 to 42) are overhead jib and hook art on the above plane. They are walkable on purpose: the player walks under the crane. The earlier note that their collision was changed to solid was wrong and has been reverted. Percy stands at (23,37) on floor with floor neighbours, so he is not clipping a building there.
