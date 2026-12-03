# ANSWERS, round 2, 2026-12-02. Plain words, from the code.

## What "AESON" at the top of the pause menu is

It was the hero's name in data/characters/party.json. The pause menu draws the party name at the top (pp_pause_menu_draw), and the party file still said "Aeson", an old placeholder name. The roster in the same file says the player's character is Zander, and the game plays as Zander everywhere else. So AESON was a leftover name showing in the one place that reads the party file directly. Fixed: the hero is now "Zander" in party.json, so the pause menu says ZANDER.

## Why everyone is frozen: afraid versus frozen

There is no "frozen" status effect in this game. The word you saw is "Frightened", plus "Terrified". They are two different fear effects from data/status_effects.json, applied by kill tier in pp_battle_apply_fear:

- Frightened (tier 2 and up, the run's kill count at 3 or more): the enemy cowers and hits at 70 percent damage. It lasts 99 turns, so it looks permanent. That is the "everyone is frozen" feeling: enemies hit softly all fight.
- Terrified (tier 3, kill count 6 or more): the enemy is too scared to attack on its first turn. One turn only.

So: frightened = weakened for the whole fight, terrified = skips its first attack. Neither one freezes movement. Police are immune to terrified (every police enemy row lists it in immune_to, and pp_battle_apply_fear skips police by id). Morgan is immune to both. Bosses never get either from kill tier.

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
- Frightened: enemy cowers, hits at 70 percent. 99 turns.
- Terrified: enemy skips its first attack. 1 turn.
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
