MANIFEST G7 (post credits systems), 2026-12-17

New resources for the integrator to register. The .yyp was NOT edited by G7.

1. Script pp_postcredits
   File: game/scripts/pp_postcredits/pp_postcredits.gml
   File: game/scripts/pp_postcredits/pp_postcredits.yy
   Add this entry to the Scripts resources list in game/PrimordialParadox.yyp
   (same shape as pp_police, alphabetical spot near pp_pause_menu and pp_police):
    {
      "id": {
        "name": "pp_postcredits",
        "path": "scripts/pp_postcredits/pp_postcredits.yy"
      }
    },

2. Datafile postcredits.json
   File: data/postcredits.json (mirrored to game/datafiles/postcredits.json by tools/sync_data.py)
   Add this GMIncludedFile entry to game/PrimordialParadox.yyp (same shape as shop.json):
    {
      "$GMIncludedFile": "",
      "%Name": "postcredits.json",
      "CopyToMask": -1,
      "filePath": "datafiles",
      "name": "postcredits.json",
      "resourceType": "GMIncludedFile",
      "resourceVersion": "2.0"
    },
   Then run: python tools/sync_data.py
   And load it in game/scripts/pp_data/pp_data.gml next to the shop line:
        postcredits: pp_data_json("postcredits.json"),
   (pp_postcredits_cfg already falls back to literal tables, so the game runs before this line
   lands; the datafile is the source the tests pin.)

Integrator hooks NOT wired by G7 (forbidden territory, one line each):
- Battle director status apply (G2A): when a g7_* status is applied to the player, call
  pp_postcredits_apply(status_id). That starts the step timed overworld fields: reversed controls
  (pp_postcredits_reversed), palette swap (pp_postcredits_palette), rhyming ACT answers
  (pp_postcredits_rhyming, read by ACT text), lucky money is already read by pp_shop_sell, and
  the teleport blink runs from pp_postcredits_step which IS wired in pp_overworld_step.
- Pause menu (G1): draw pp_postcredits_master_bolt_label() (for example MASTER BOLT 2/4) on the
  objectives screen. G7 did not touch pp_pause_menu.gml; a test pins that.

Already wired by G7 (small hooks, backups kept):
- pp_overworld.gml: pp_postcredits_begin() in pp_flow_credits_start before the pre credits save;
  pp_postcredits_actor_hidden gate plus look carry in pp_overworld_actor_new; pedestrian_npc sheet
  and look frame in pp_world_actor_sheet and pp_overworld_draw_actors;
  pp_postcredits_battle_finished after pp_route_battle_finished; pp_postcredits_step beside
  pp_police_step.
- pp_police.gml: van_boss first slot at heat 5 in pp_police_type_for; star glyph in pp_police_hud_draw.
- pp_shop.gml: pay_wanted_fine service row in pp_shop_step and its price in pp_shop_draw;
  pp_postcredits_money_mult in pp_shop_sell.

What already existed and was reused (not rebuilt): wanted heat, decay, police roster, scaling and
HUD cells (data/project.json heat, pp_police.gml); pedestrian encounters and looks (walk_* rows,
ped_ow_v1 frames 8 to 29); the actor fight ask; items and status effects; shop and gold ledger.
G7 gaps added: armoured van boss at heat 5, wanted fine at a shop, reset on death, star glyphs,
post credits NPC actors with dialogue, Master Bolt Remade mission, Ye Olde Curiosities shop items.

Known caveats:
- pc_percy_after and pc_davy share the walk_crane_op encounter. Killing either sets that
  encounter enemy killed flag, so the other can no longer be fought (talking still works through
  the spared variant rules). Split needs a new pedestrian encounter if Nayil wants both kills.
- Mrs Oddbody opens her shop on confirm, so she never gets the fight ask. Every other roster NPC
  can be attacked and killed.
- The fine row in the shop shows the live fine price; its stored price 15 is a placeholder for the
  0 star case and is never charged (the service path computes the real cost).

Tests: python -m pytest tests/test_postcredits_g7.py -q (19 passed)
       python tools/check_data.py (all files pass)
       Neighbours: test_police, test_police_contact, test_police_lifecycle, test_police_spare,
       test_police_wanted, test_calm_world, test_shop_menu, test_kirin_calm_equip,
       test_corruption, test_morality (96 passed in those runs).
No build run (integrator builds). No Meta call spent: NPC lines were written directly in the
existing dialogue style and pinned to the 28 character, 3 line per page box limits by check_data.
