# ANSWERS, round 2, 2026-12-02. Plain words, from the code.

## What "AESON" at the top of the pause menu is

It was the hero's name in data/characters/party.json. The pause menu draws the party name at the top (pp_pause_menu_draw), and the party file still said "Aeson", an old placeholder name. The roster in the same file says the player's character is Zander, and the game plays as Zander everywhere else. So AESON was a leftover name showing in the one place that reads the party file directly. Fixed: the hero is now "Zander" in party.json, so the pause menu says ZANDER.

## Why everyone is frozen: afraid versus frozen

FROZEN is a real short label in this game, and the earlier version of this section was wrong to say there is no frozen status. In data/status_effects.json the effect with id terrified has short FROZEN, skip_attack true, duration 1 turn, inflict line "* {target} freezes." The effect with id frightened has short AFRAID, duration 99 turns, and no skip_attack. They are two different fear effects from data/status_effects.json, applied by kill tier in pp_battle_apply_fear in game/scripts/pp_battle_director/pp_battle_director.gml:

- Frightened, short AFRAID (tier 2 and up, the run's kill count at 3 or more): the enemy cowers and hits at 70 percent damage. It lasts 99 turns, so it looks permanent. That is the "everyone is frozen" feeling: enemies hit softly all fight.
- Terrified, short FROZEN (tier 3, kill count 6 or more): the enemy is too scared to attack on its first turn. One turn only. Its badge glyph is shiver and its label is FROZEN.

The stray line in knowledge/round2-2026-12-02/vis-main-003-pier.png reads, left to right: a frightened badge (glyph drop, turns left capped to 9 by min(9, turns_left) in pp_battle_draw_status_badge, so 99 shows as 9), then a terrified badge (glyph shiver, 1 turn left), then the word FROZEN. FROZEN is only the last effect's short label: pp_battle_draw_status_row prints the short of the last effect in the list and no label for the earlier badge, so the AFRAID effect is on screen as a glyph and a 9 with its name missing. No badge in that line is a bottle. The bottle glyph in pp_battle_status_glyph belongs to drunk, which is not in that fight. The shiver glyph is a #..#..# pattern, which reads as a small checkered square at game scale, and the drop glyph is the other small icon.

Nothing is stuck frozen. Terrified lasts 1 turn and pp_battle_tick_effects counts it down at the close of the round, so it expires after the enemy's first turn. Frightened lasts 99 turns, so the AFRAID badge stays for the whole fight, and the cap to 9 hides the real number. Neither one freezes movement. Police are immune to terrified (every police enemy row lists it in immune_to, and pp_battle_apply_fear skips police by id). Morgan is immune to both. Bosses never get either from kill tier.

The draw path is pp_battle_draw_plate_b in game/scripts/pp_battle_director/pp_battle_director.gml, which calls pp_battle_draw_status_row for the enemy at the plate's y plus its height plus 2 pixels, with no backing box behind the badges or the label. The same row is called for the party in pp_battle_draw_party_b at the panel's y minus 11, also with no backing box. So every battle with an active effect on either side draws the same unboxed line over the field.

## Every status effect and what it does (data/status_effects.json, 22 effects)

- Tipsy: speed halved. A tipsy enemy hits at half damage. 3 turns.
- High: commands swap at random. A high enemy may whiff. 3 turns.
- Hungover: lose 2 HP at the end of every turn. Cured by Builders Tea. 4 turns.
- Snow: wired. The party acts twice this turn. 1 turn.
- Charm: target skips its next attacks. 2 turns.
- Blind: target misses its next attack. 1 turn.
- Drunk: tipsy plus stumbling. Half speed, commands may swap, enemy hits weaker and may whiff. 3 turns.
- Poison: lose 2 HP at the end of every turn, never the last HP. Cured by Builders Tea. 3 turns.
- Regen: recover 2 HP at the end of every turn. Party only. 2 turns.
- Frightened (short AFRAID): enemy cowers, hits at 70 percent. 99 turns.
- Terrified (short FROZEN): enemy skips its first attack. 1 turn.
- Seasick: SOUL moves at 60 percent speed, commands may swap, enemy hits softer. 3 turns.
- Full: SOUL at 70 percent speed, regain 2 HP a turn. 2 turns.
- Saucy: SOUL slides at 130 percent speed, commands may swap. 3 turns.
- Smug: target hits at 85 percent damage. 3 turns.
- Pride: regain 1 HP at the end of every turn. 4 turns.
- Puffed: SOUL moves at 115 percent speed, commands may swap. 3 turns.
- Wheezy: lose 1 HP at the end of every turn. 3 turns.
- Mellow: SOUL at 60 percent speed, commands may swap, regain 1 HP a turn. 3 turns.
- Jittery: act twice, then lose 2 HP at the end of every turn. 2 turns.
- Technicolour (tripping): commands swap 40 percent of the time, SOUL at 90 percent speed. 3 turns.
- Shroomed: commands swap 30 percent of the time, SOUL at 80 percent speed. 3 turns.

## Where the dealer is

The dealer is "bloke_bins", on the southampton_town_quay map at tile (41, 18), kind "dealer", shop "bloke_by_the_bins". He is calm_only: he only appears after every counted encounter is killed (all_encounters_killed). He uses overworld frame 7 on the pedestrian sheet, which is the dealer frame, distinct from the crowd frames (0 to 6) and the pedestrian frames (8 and up). That is why you could not find him: before the calm quay he is not on the map at all.
