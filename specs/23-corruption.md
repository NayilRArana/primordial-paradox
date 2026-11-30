# 23. Corruption scaling (2026-11-30)

The gods' magic is cruel and it leaks into the reincarnated, the way it does for Chara in Undertale and for the player and Kris in Deltarune: the more you kill, the stronger you get, and it is tempting, and it costs something.

Rule. `pp_kill_tier()` (0 to 3, from `data/project.json` `kill_tiers` [1, 3, 6]) indexes the `corruption` table in `data/project.json`:

- `weapon_mult` [1.0, 1.15, 1.3, 1.5] and `power_mult` [1.0, 1.2, 1.4, 1.7], strictly ascending, tier 0 is 1.0.
- `weapon_cap` 18 and `power_cap` 24: a raised hit is capped, and is never below the base hit (`pp_corrupt_damage`).
- Applied to the player's bar FIGHT (crit included, it is the same number), reticle shots and crit shot, and POWER damage. Never to enemy damage, never to ITEM damage.
- Tier 0 returns the base value, so a spare route (no kills) never gets the bonus.
- Fairness: Percy has 40 hp; the highest single hit is 24 (Sky Splitter), the bar knife tops at 18. A perfect three shot flintlock FIGHT at tier 3 can still reach about 42; that is the price of six kills.

Flavor, all data. Weapon rows may carry `attack_line_by_tier` and `damage_line_by_tier` (3 entries, tiers 1 to 3) and `description_by_tier` (4 entries, tiers 0 to 3, shown in the pause menu EQUIP view; the only indicator, there is no bar). The first time each tier is reached after a kill, the result board adds dialogue `corrupt_rise_1` to `corrupt_rise_3` once, tracked by the flags `corrupt_seen_1` to `corrupt_seen_3`.

Powers and weapons. Zander's base power is Static Jab (wielder zander, 8); Sky Splitter replaces it once unlocked (the strongest unlocked power of a wielder is used). Tide Step is Percy's (wielder percy) and is never a fallback for another member. Dad's Good Knife (wielder zander, first row) is Zander's default; Master Bolt becomes owned at kill tier 2 (`own_kill_tier`) and is equipped from the EQUIP view.

Tests: `tests/test_corruption.py`.
