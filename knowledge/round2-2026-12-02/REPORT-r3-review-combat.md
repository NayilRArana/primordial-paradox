# REPORT r3-review-combat. Adversarial review of lane r3-combat (R19 chance drops, R02 trident pass on death).

Read only except this report. No game, data or test file was edited.

## Diff read

git diff on data/enemies/all.json, data/schemas/enemies.schema.json, game/scripts/pp_battle_director/pp_battle_director.gml, tests/test_r3_combat.py, plus knowledge/round2-2026-12-02/REPORT-r3-combat.md. The diff matches that report: drops inserted on all 38 enemies, schema drop def, pp_battle_roll_drop plus kill block wiring in pp_battle_record, and a new 7 test file.

## Findings

### 1. Drop roll RNG crash when _battle.rng is missing: CLEAN

pp_battle_roll_drop at game/scripts/pp_battle_director/pp_battle_director.gml:1845 calls pp_rng_int(_battle.rng, 0, 99) with no rng guard. pp_rng_int at game/scripts/pp_rng/pp_rng.gml:26 dereferences _rng.state, so a battle with no rng would crash there. No such battle can be built in game/: the only constructor is pp_battle_new, which always sets rng: pp_rng_new(_encounter.seed) at pp_battle_director.gml:141, and the only caller is game/scripts/pp_app/pp_app.gml:384. Every other rng use in the director is equally unguarded (lines 951, 961, 1369, 1426, 1458), so this lane introduces no new crash surface. Probe output: rng_use lines listed above, pp_battle_new_callers = pp_app.gml:384 only.

### 2. percy_dead set on any path other than the Percy kill: CLEAN

Search across game/scripts for percy_dead returns exactly five hits, all in pp_battle_director.gml: comment at 261, banner read at 1720, comment at 1902, pp_ledger_set_flag at 1905, _battle.percy_dead = true at 1906. The set sits inside the kill block at 1873, inside !_battle.defeated at 1869, guarded by string(_battle.enemy.id) == "percy" at 1904. The spare path (gold at 1910 accepts kill or spare) cannot reach it. Probe output: percy_enemy_ids=['percy'] total=1, so exactly one enemy row can trigger it. The banners at 1715 to 1721 also check !_battle.defeated, so a defeat never prints either line.

### 3. Zander equips the trident before the flag through another equip path: SUSPECT (latent), no live bypass

pp_equip_set at pp_battle_director.gml:351 to 362 checks pp_equip_owned and never checks pp_equip_wields. Probe output: pp_equip_set_checks_wields=False checks_owned=True. So the gate lives only in pp_equip_list (328 to 336), which filters by pp_equip_wields. Both live call sites feed pp_equip_set from that filtered list: director 492 via pp_battle_equip_list (388 to 391), and pp_pause_menu.gml:123 via pp_equip_list at 116. The shop cannot bypass it either: pp_shop_buy at game/scripts/pp_shop/pp_shop.gml:83 to 100 only pushes the row into ledger.items and never sets an equip flag or calls pp_equip_set, and the trident is not in data/shop.json inventory (probe: trident_in_shop=False). The trident row has no equip_flag (probe: equip_flag=None, own_flag=None), so even a direct pp_equip_set(trident) call hands Zander nothing; it would only clear Percy wielder equip flags and return true. Conclusion: no live path equips the trident for Zander before percy_dead, but pp_equip_set trusts its caller. A future caller passing a raw row would bypass the wield gate. That is a latent footgun, not a live bug, so SUSPECT, not CONFIRMED BUG.

### 4. Every drop id exists in data/items.json: CLEAN

Probe output: enemies=38 drops_per_enemy_set=[1] missing_drop_ids=[] chance_min=25 chance_max=40 distinct_chances=[25, 28, 30, 32, 35, 38, 40]. All 38 drop ids resolve to items. No drop item is a weapon, so no drop can hand out a weapon row.

### 5. Drop grant ignores max_carry: SUSPECT

pp_battle_roll_drop at 1853 to 1854 pushes count copies (count clamped 1 to 99) with no cap check, and probe shows roll_drop_mentions_max_carry=False. pp_shop_buy at pp_shop.gml:93 to 95 enforces max_carry and the save cap before pushing. All 38 drop items carry max_carry 3 to 8 (probe drop_item_detail lines), so repeated drops can push the bag past max_carry. No crash is proven (GML cannot run under this review), so SUSPECT, not CONFIRMED BUG. The grant does alias _battle.ledger.items = _battle.actor.items at 1857, which is how the copy reaches the save.

### 6. Double roll on double record: CLEAN

pp_battle_record is called only behind if (!_battle.recorded) guards at 1686 and 2232, and sets _battle.recorded = true at 1930, so the drop rolls at most once per fight.

### 7. First winning drop returns, later entries never roll: CLEAN on current data

1859 returns _item after the first winning entry. With exactly one drop entry per enemy (probe drops_per_enemy_set=[1]) this has no effect today. Noted only so a future multi drop row knows the semantics.

### 8. Lane report follow up on test_r2_round2.py: already resolved in this tree

REPORT-r3-combat.md check 4 reported tests/test_r2_round2.py::test_every_enemy_has_a_reward failing on a stale "drops" not in e assertion. That test now passes: line 129 reads "# R19 ships drops on every enemy", and the standalone run passes (see checks). Another lane has already flipped that assertion, so it is not an open clash.

## Verdicts

R19 chance drops: PASS. Drop ids all resolve, the roll uses the fight seeded stream with no new crash path, and the grant reaches the ledger bag. One SUSPECT: drops bypass max_carry.
R02 trident pass on death: PASS. percy_dead is set only on the Percy kill, the spare path never sets it, and no live equip or shop path gives Zander the trident early. One SUSPECT: pp_equip_set does not itself check pp_equip_wields, so the gate depends on callers using pp_equip_list.

No CONFIRMED BUG was found in the r3-combat changes. Nothing was fixed, per the brief.

## Exact checks run and results

1. .venv/Scripts/python.exe -m pytest tests/test_r3_combat.py -v: 7 passed in 2.11s. All seven tests PASSED, exit 0.
2. .venv/Scripts/python.exe tools/check_data.py: "check_data: all files pass", exit 0.
3. .venv/Scripts/python.exe tools/audit_gml_calls.py: "audit_gml_calls: 1027 function(s), 0 problem(s)", exit 0.
4. .venv/Scripts/python.exe -m pytest tests/test_r2_round2.py::test_every_enemy_has_a_reward -v: 1 passed in 1.90s, exit 0. This contradicts the lane report check 4, see finding 8.
5. Probe script C:/Users/naran/AppData/Local/hermes/profiles/gamedev/cache/scratch/r3_probe.py run with .venv/Scripts/python.exe: 38 enemies, one drop each, no missing drop ids, chances 25 to 40 across 7 distinct values; trident_in_shop=False; trident equip_flag=None own_flag=None; percy_dead hits only in pp_battle_director.gml at 261, 1720, 1902, 1905 (read as 1906 in probe counting), 1906 (1907 in probe counting); pp_equip_set checks owned but not wields; pp_battle_new sole caller pp_app.gml:384; roll_drop mentions no max_carry and no rng guard.
