# Balance proposals (verified against the real data and code, 2026-11-25)

Sources checked: `data/encounters/all.json`, `data/enemies/all.json`, `data/characters/party.json`, `data/shop.json`, `data/items.json`, `data/status_effects.json`, and the GML that reads them (`pp_battle_director.gml`, `pp_battle_text.gml`, `pp_shop.gml`). The Ember reviews (`balance_review.json`, `shop_review.json`, `effects_review.json`) only saw the encounter, shop and status files, so most of their findings rested on fields they could not see. Nothing here has been applied. Data changes go in `data/` and then through `tools/sync_data.py` (the copies in `game/datafiles/` and `output/` are generated); run `tests/` before and after.

## Verified issues, with exact changes

### 1. Spare hint counts trust points, not talks (Morgan and Percy)
Evidence: `pp_battle_spare_hint` shows `trust_to_spare - trust` in `{n}`; `PPCommand.talk` adds `encounter.trust_per_talk` (2 for `morgan_gate` and `percy`) and `trust_to_spare` is 3. Morgan's hint "HEAR HIM OUT: {n} MORE TALKS." therefore reads 3, then 1, then ready; Percy's reads "ANSWER PLAINLY: 3 MORE.", "1 MORE.", ready. The spare really opens after 2 talks, while `morgan_gate.talk.talks_to_spare` says 3 and the sailor needs 3. Fix that keeps the two talk Morgan and Percy fights the 2026-11-03 playtest note asked for, and makes every count honest (2 MORE, 1 MORE, ready):

`data/enemies/all.json`, rows `morgan` and `percy`: `"trust_to_spare": 3` becomes `"trust_to_spare": 2`.
`data/encounters/all.json`, encounters `morgan_gate` and `percy`: `"trust_per_talk": 2` becomes `"trust_per_talk": 1`.
`data/encounters/all.json`, `morgan_gate.talk`: `"talks_to_spare": 3` becomes `"talks_to_spare": 2` (documentation only; no GML reads it).

Alternative if Nayil wants 3 talks everywhere: leave `trust_to_spare` at 3 and set `trust_per_talk` to 1 only; the hints then read 3, 2, 1 and match the talk block. Check `tests/` for any pin on these numbers first (not checked).

### 2. Bear Spray inflicts a status that does not exist
Evidence: `items.json` bear_spray has `"inflicts": "blind"` and the use line "{enemy} cannot see."; `status_effects.json` has no `blind`, and `pp_battle_apply_effect` silently returns when the id is unknown. So the 12 g item (the second most expensive in the shop) is only an 8 damage hit. Add the effect, using the one mechanic the code already supports (`skip_attack`):

```json
{"id": "blind", "name": "Blind", "description": "Target misses its next attack.", "duration_turns": 1, "stacking": "refresh", "tick_effect": "none", "tick_amount": 0, "skip_attack": true, "applied_by": ["bear_spray"], "inflict_line": "* {target} cannot see.", "expire_line": "* {target} blinks it clear."}
```
Append to `status_effects.status_effects` in `data/status_effects.json`.

### 3. Three shop items do nothing yet (the reverse of "overpowered")
Evidence: the only status mechanics in the code are `tick_effect hp_loss` (hungover) and `skip_attack` (charm, and blind after fix 2). Nothing reads `speed_multiplier_percent`, `arena_move_multiplier_percent`, `turn_order_penalty`, `command_swap_chance_percent`, `swap_pool` or `actions_per_turn` (searched `game/` and `tools/`). So Warm Lager (tipsy, 6 g), Dodgy Brownie (high, 8 g) and Triple Espresso (snow, 7 g) print a status line and change nothing. The Ember claims of triple slow stacking, a 50 percent swap and a double action win button are not real in this build.
Smallest safe change until the mechanics exist: remove the three rows from `data/shop.json` `shops[0].inventory`:
```json
{"item": "warm_lager", "price": 6},
{"item": "dodgy_brownie", "price": 8},
{"item": "triple_espresso", "price": 7}
```
When the mechanics are implemented, start from the reviewer's useful notes: keep only one of the two tipsy slows, keep swap chance at 25 to 30 percent and never swap into ITEM, and give snow a cost (one extra action on the first turn only, or an HP price); the effect values are untested.

### 4. Builders Tea cures a status the player can never receive
Evidence: `builders_tea` cures `hungover`; hungover is applied only by `cold_kebab` (target enemy). `applied_by` lists `enemy_attack` but no enemy row in `enemies/all.json` has an `inflicts` field, and nothing in the GML applies an effect to the actor except items. Result: a 3 g item that cannot be used. Remove it from the shop until an enemy attack inflicts hungover:
```json
{"item": "builders_tea", "price": 3}
```
(delete from `data/shop.json` `shops[0].inventory`). Alternative: add `"inflicts": "hungover"` to one early enemy attack row, which also gives the 5 turn tick a reason to exist.

### 5. Hungover is too weak to matter
Evidence: 1 HP a turn for 5 turns, floored at 1 by `pp_battle_tick_effects`, so at most 5 damage for a 5 g Cold Kebab and a turn spent, against a free knife hit of 2 to 12. Change in `data/status_effects.json`, effect `hungover`:
`"tick_amount": 1` becomes `"tick_amount": 2` and `"duration_turns": 5` becomes `"duration_turns": 4` (8 total, still floored at 1 HP, still curable).

### 6. Dangling reference in status_effects.json
`charm.applied_by` lists `"molly_item"`, which exists nowhere in the data or code. Change `"applied_by": ["lynx_africa", "molly_item"]` to `"applied_by": ["lynx_africa"]`.

## Checked and not an issue (reviewer findings that do not survive the data)

| claim | verdict | evidence |
|---|---|---|
| Gold economy absent; kill and spare pay nothing | false alarm | `shop.json` `gold_drops` (navy_sailor 3, deck_hound 5, morgan 15, percy 20, defaults 5 to 15 and 25 to 50) read by `pp_battle_gold_drop`; the win line prints "Got N gold." A kill and a spare both pay once. A run to Morgan earns 23 g against a 3 to 15 g price band for most items; the 12 g and 15 g items are the mid game goal. |
| No HP or damage data, sailor may kill before 3 talks | false alarm | `enemies/all.json`: navy_sailor 24 HP, attack 2 flat; party hero 20 HP; deck_hound 2 HP, attack 2; morgan 28 HP, attack 2 to 3; percy 40 HP, attack 3 to 5 rising to 4 to 6. Three sailor turns cost at most 6 HP of 20. |
| Percy has no talk block, spare undefined | false alarm | His spare gate is `trust_to_spare` 3 on the enemy row plus the `talk_mercy` table in the encounter (read by `pp_talk_boost`); the real defect is the hint math in item 1. |
| Morgan has two mercy systems | low, no change | `talk.mercy_per_option` (20) is shadowed by `talk_mercy.soften` (50) because `pp_talk_apply` lets the table win; harmless but dead config. Only the `talks_to_spare` text is wrong (item 1). |
| deck_hound pacing 48 s vs 90 s, trust 1 vs 2 | not an issue | The 48 s band is the FIGHT path by design (encounter `pacing.source`); the TALK path is the slow route. `trust_per_talk` 1 on regular enemies and 2 on bosses is the item 1 mismatch, not a separate issue. |
| deck_collapse forced defeat needs flags | not an issue | `forced_defeat: true` already marks it as scripted. |
| Names Title Case, descriptions over 28 chars | false alarm | `pp_shop.gml` wraps descriptions at 26 columns in a 3 line area (the longest, 57 chars, takes 3) and draws names with the normal font; the dialogue box rules do not apply to the shop. |
| cold_kebab, warm_lager, triple_espresso, dodgy_brownie, lynx_africa, bear_spray have no item definition | false alarm | all six are in `items.json` with kind, target, duration and use lines. |
| Full English "HP fully restored" contradicts heal 20 | false alarm | hero max HP is 20, so 20 is a full heal. |
| Salve missing from the shop | by design | it is the reward and starting item, not for sale. |
| Heal efficiency inverted (pot noodle 0.50 g/HP, pasty 0.80, full english 0.75) | true but fine | with 20 max HP and one turn per item, bigger heals save turns; no change recommended. |
| Charm theme mismatch ("overwhelmed") | not an issue | item use line and status inflict line agree; it is the Lynx joke. |
| Irn-Bru 2.5 g per WILL | not an issue | will_max is 3, so 2 will is two thirds of the bar. |
| Difficulty curve not derivable | partly true | beat, turns and seconds exist only for sailor, hound and the forced defeat; add pacing for morgan_gate and percy when the demo timing is locked (not a data bug today). |

Method note: findings were checked by reading the data and the GML call sites; none was run in the game, so items 1 to 5 should get one playtest pass after the edit.
