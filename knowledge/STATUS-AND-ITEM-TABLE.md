# Status and item table (playtest batch 2026-12-13, Phase B)

Audit result: every status below has at least one real engine effect (tick, SOUL speed, command swap, enemy damage, skipped attack, extra action, lost turn). Fixed in this phase: TRIPPING did nothing (now 30 percent chance to lose the turn, 20 percent command swap, SOUL at 90 percent); JITTERY said it gave two actions but only Snow was read by the engine (now any effect with actions_per_turn 2 works); a status now says what it does every time it is applied, not only the first; every status carries a plain sentence (field `plain`) shown on apply and in the menu.

Party effects the engine applies: tick (hp gain or loss at end of turn), arena_move_multiplier_percent (SOUL speed), command_swap_chance_percent, lose_turn_chance_percent, actions_per_turn. Enemy effects: skip_attack, enemy_attack_multiplier_percent, command_swap_chance_percent (read as a whiff chance), tick.

## Statuses

| id | what it does (plain) | tick | SOUL % | swap % | enemy dmg % | other |
|---|---|---|---|---|---|---|
| tipsy | Slower SOUL. A tipsy enemy hits softer. | none  | 50 | - | 75 | - |
| high | Commands may swap. A high enemy may whiff. | none  | - | 35 | - | - |
| hungover | Lose 2 HP each turn. Builders Tea cures it. | hp_loss 2 | - | - | - | - |
| snow | Act twice this turn. | none  | - | - | - | 2 actions |
| charm | Cannot attack while it lasts. | none  | - | - | - | skips attack |
| blind | Misses its next attack. | none  | - | - | - | skips attack |
| drunk | Slower SOUL, commands may swap. Enemy hits softer. | none  | 50 | 25 | 70 | - |
| poison | Lose 2 HP each turn, never the last. | hp_loss 2 | - | - | - | - |
| regen | Recover 2 HP each turn. | hp_gain 2 | - | - | - | - |
| frightened | The enemy hits at 70 percent. | none  | - | - | 70 | - |
| terrified | Too scared to attack this turn. | none  | - | - | - | skips attack |
| seasick | Slower SOUL, commands may swap. | none  | 60 | 20 | 80 | - |
| full | Slower SOUL, but regain 2 HP each turn. | hp_gain 2 | 70 | - | - | - |
| saucy | Faster SOUL, commands may swap. | none  | 130 | 15 | - | - |
| smug | The enemy hits at 85 percent. | none  | - | - | 85 | - |
| pride | Regain 1 HP each turn. | hp_gain 1 | - | - | - | - |
| puffed | Faster SOUL, commands may swap. | none  | 115 | 10 | - | - |
| wheezy | Lose 1 HP each turn. | hp_loss 1 | - | - | - | - |
| mellow | Slower SOUL, commands may swap, regain 1 HP a turn. | hp_gain 1 | 60 | 20 | - | - |
| jittery | Act twice, then lose 2 HP each turn. | hp_loss 2 | - | - | - | 2 actions |
| tripping | May trip and lose the turn. Commands may swap. | none  | 90 | 20 | - | lose turn 30% |
| shroomed | Commands may swap. Slower SOUL. | none  | 80 | 30 | - | - |

## Items (battle bag and shops)

| id | kind | numbers | status | drawback |
|---|---|---|---|---|
| salve |  | 6 | - | - |
| cornish_pasty | heal | 10 | - | - |
| chip_butty | heal | 6 | - | - |
| full_english | heal | 20 | - | - |
| builders_tea | cure |  | hungover | - |
| irn_bru | will_heal | 2 | - | - |
| pot_noodle | heal | 4 | - | - |
| warm_lager | inflict |  | tipsy | - |
| dodgy_brownie | inflict |  | high | - |
| cold_kebab | inflict |  | hungover | - |
| triple_espresso | inflict |  | snow | - |
| lynx_africa | inflict |  | charm | - |
| bear_spray | attack | 8 | blind | - |
| brick | attack | 15 | - | - |
| spiced_rum | heal | 8 | - | tipsy |
| cheap_lager | heal | 5 | - | tipsy |
| navy_grog | heal | 16 | - | hungover |
| energy_drink | will_heal | 6 | - | hungover |
| cough_syrup | heal | 10 | - | high |
| mystery_pill | heal | 14 | - | high |
| kebab_wrap | heal | 9 | - | hungover |
| farmhouse_scrumpy | inflict |  | tipsy | - |
| sea_shanty_cd | inflict |  | charm | - |
| pickled_egg | inflict |  | hungover | - |
| pint_glass | attack | 9 | blind | - |
| flaming_shot | attack | 12 | - | tipsy |
| black_coffee | cure |  | tipsy | - |
| cold_flannel | cure |  | high | - |
| greggs_sausage_roll | heal | 8 | - | full |
| meal_deal | heal | 7 | - | regen |
| brickies_flask | inflict |  | charm | - |
| spoons_pint | will_heal | 8 | - | hungover |
| curry_sauce_sachet | inflict |  | saucy | - |
| ferry_ticket | inflict |  | seasick | - |
| victoria_sponge | heal | 12 | - | - |
| staffie_treat | inflict |  | charm | - |
| saints_scarf | inflict |  | pride | - |
| tote_bag | inflict |  | smug | - |
| bag_of_chips | heal | 5 | - | - |
| parking_ticket | inflict |  | blind | - |
| prosecco_bottle | inflict |  | tipsy | - |
| commentary_radio | inflict |  | charm | - |
| hot_cross_bun | cure |  | hungover | - |
| fruity_disposable | heal | 3 | - | puffed |
| roll_up | will_heal | 6 | - | wheezy |
| suspicious_roll | heal | 5 | - | mellow |
| snow_day_powder | inflict |  | jittery | - |
| technicolour_blotter | inflict |  | tripping | - |
| mystery_mushrooms | heal | 9 | - | shroomed |
| special_brew | inflict |  | drunk | - |
| nicotine_pouch | will_heal | 4 | - | puffed |

Every item's status id exists in the status table (checked by tests/test_status_audit.py). Every will_heal item restores more than 0 WILL (2 to 8).
