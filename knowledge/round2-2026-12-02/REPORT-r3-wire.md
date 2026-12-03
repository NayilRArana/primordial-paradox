# REPORT r3-wire. Lane r3-wire, 2026-12-02.

Status: DONE.

## Intro file found
PERCY SKYE / Reincarnation of Poseidon is in data/dialogue/all.json id quay_percy_intro, shown by the battle director in pp_battle_step_intro via pp_battle_say. The Percy boss intro screen file is game/scripts/pp_battle_director/pp_battle_director.gml, where the stance image is drawn. No separate GML file under game/scripts carries that text.

## What changed per file
- game/scripts/pp_overworld/pp_overworld.gml (line 2022): PP_PERCY_SHEET now "percy_ow_r3" (was percy_ow_v2). Fallback kept: pp_world_actor_sheet still returns it only when pp_art_has(PP_PERCY_SHEET), else the sailor sheet.
- game/scripts/pp_battle_director/pp_battle_director.gml:
  - pp_battle_new: new battle local field enemy_battle_sprite (""). Battle local on purpose: the enemy row is the shared data struct, writing its battle_sprite would leak the transform into the next fight.
  - pp_battle_enemy_phase_sync: on a crossing, if the phase row has sprite, set _battle.enemy_battle_sprite = string(_row.sprite). That is the swap of the enemy battle_sprite to the phase sprite when present.
  - pp_battle_enemy_big_name: reads enemy_battle_sprite first, then the row battle_sprite, then id plus suffix, as before.
  - pp_battle_bg_strips: added "deck_night_r3" and "quay_dusk_r3" so bg_battle names in that form resolve.
  - pp_battle_draw_field: during PPBattlePhase.intro on the quay_percy_intro dialogue, draws "boss_stance_r3" at the field origin when the art index has it, else falls back to the strip. Title text and timing untouched: pp_battle_step_intro still enters the dialogue on the same step and the message window still draws over the field.
- data/enemies/all.json: Morgan battle_sprite "morgan_navy_big"; his 60 percent phase gains "sprite": "morgan_pirate_big". Both sheets indexed in game/datafiles/art/title_manifest.json.
- data/schemas/enemies.schema.json: phase def gains optional "sprite" string; enemy def gains optional "battle_sprite" string (it was already read by GML but missing from the closed schema, so the new Morgan row failed validation until this was added).
- data/encounters/all.json: bg_battle overrides, background values unchanged. tutorial_sailors: "bg_battle_deck_night_r3"; percy and morgan_gate: "bg_battle_quay_dusk_r3". pp_battle_bg_name reads bg_battle before background, and pp_battle_bg_clean now resolves both _r3 names to indexed strips. No encounter row in the file named bg_battle_deck_night or bg_battle_quay_dusk in any form (verified by search); the three named fights above are the deck night and quay dusk fights, so they are the rows that used those strips. Other rows resolve as before.
- tests/test_r3_wire.py: new, 7 tests. Percy macro points at percy_ow_r3 with the pp_art_has fallback kept; Morgan row and phase sprites name indexed sheets; phase schema accepts sprite and the whole enemies file validates; phase crossing swaps the battle sprite in GML; stance image is drawn in the intro file and the dialogue still carries PERCY SKYE / Reincarnation of Poseidon; encounter bg names resolve to _r3 strips with no old strip names left; no em or en dashes in touched files.
- This report.

## Exact checks and results
1. .venv/Scripts/python.exe -m pytest tests/test_r3_wire.py tests/test_r3_combat.py tests/test_schemas.py -q : 35 passed in 22.90s. Exit 0.
2. .venv/Scripts/python.exe tools/check_data.py : "check_data: all files pass". Exit 0.
3. Extra: .venv/Scripts/python.exe -m pytest tests/test_battle_room_sprites.py tests/test_battle_draw.py tests/test_enemy_sprites_resolve.py -q : 41 passed, 2 xfailed. Exit 0.

## Notes
The phase swap is battle local, not a write to the shared enemy data struct, for the reason above. Reported here so the orchestrator does not read it as a missing swap: pp_battle_enemy_big_name returns the phase sprite from the crossing on, which is the observable swap.
