# Status ids the battle engine supports (lane STATUS, 2026-11-28)

Source of truth: data/status_effects.json (duration, rules, lines). Items name an id; the engine reads the rules from the data row, so balance edits happen in one place.

## Use from items.json
- Inflict: { "kind": "inflict", "inflicts": "<id>", "target": "enemy" | "self" }. An id with "self_only": true (snow, regen) is ignored on the enemy.
- Cure: { "kind": "cure", "cures": "<id>" } removes it from the party.
- Attack plus status: { "kind": "attack", "damage": N, "inflicts": "<id>" } (enemy).
- Duration: the item's own `duration_turns` wins when present, otherwise the status row's `duration_turns` (STATUS2, 2026-11-28; this reverses the first version of this doc). One status turn is one full round; it counts down at the end of the round it was applied.
- If the item has `use_lines`, the engine prints only those. With no use_lines it prints the status row's `inflict_line`.
- Unknown ids do nothing silently, so use only the ids below. Alias: "hangover" works as "hungover".

## Ids
| id | on the party | on the enemy | turns | cure |
|---|---|---|---|---|
| tipsy | SOUL moves at 50% in the dodge | its hit lands at 75% damage | 3 | wears off |
| drunk | SOUL 50% and each command 25% likely to swap | its hit at 70% damage, 25% it whiffs | 3 | builders_tea |
| high | each command 35% likely to be swapped for another live one | 35% chance it whiffs its attack | 3 | wears off |
| hungover | lose 2 HP at round end (never below 1) | same, never below 1 | 4 | builders_tea |
| poison | lose 2 HP at round end (never below 1) | same | 3 | builders_tea |
| regen | gain 2 HP at round end (party only) | ignored | 2 | wears off |
| snow | act twice: the party gets a second round of commands before the enemy answers (party only) | ignored | 1 | wears off |
| charm | n/a | skips its next attack(s) | 2 | wears off |
| blind | n/a | skips its attack | 1 | wears off |

Display: a short tag with turns left sits under the enemy plate (enemy effects) and above the party panel (party effects), for example `TIP3 HIG1` (first three letters plus turns left). Apply, tick and wear-off each print a line.

Extras: an enemy row may list `immune_to` (status ids) and gets "It has no effect." instead; an enemy row may set `inflicts_on_hit` (status id) so its hits can apply a status to the party. First application also prints the status row's `hint_actor` or `hint_enemy` line so the player learns what it does.

Drawbacks (STATUS2): an item of any kind may carry `also_inflicts` (status id), `also_target` ("self" default for the party, or "enemy") and `also_duration_turns`. The engine applies it after the main effect and prints that status's hint line. A turn counted at 1 ticks once, at the end of the round the item was used in (so a dodge in that round is still slowed or hit), 2 reaches the next round as well. No new status ids were needed: the drawbacks use tipsy, high and hungover.
