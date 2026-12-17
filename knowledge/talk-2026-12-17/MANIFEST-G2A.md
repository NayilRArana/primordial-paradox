# MANIFEST G2A (battle mechanics, 2026-12-17)

For the integrator: register the new script resource below in PrimordialParadox.yyp (team
G2A did not edit the .yyp), sync data files as usual, then build. Backups of every changed
file sit beside the originals as `<file>.bak-20261217-G2A`.

## New resources to register

Script resource (exact .yyp entry shape, matching pp_battle_commands.yy):

    {
      "$GMScript": "v1",
      "%Name": "pp_battle_act",
      "isCompatibility": false,
      "isDnD": false,
      "name": "pp_battle_act",
      "parent": {
        "name": "Scripts",
        "path": "folders/Primordial Paradox/Scripts.yy"
      },
      "resourceType": "GMScript",
      "resourceVersion": "2.0"
    }

.yy file path created:
game/scripts/pp_battle_act/pp_battle_act.yy
game/scripts/pp_battle_act/pp_battle_act.gml

## Data files

Read at run time as `encounters/act/<enemy_id>.json` (pp_data_json door); the source folder is
data/encounters/act/. Team G2B's content already lives there (including the deck_hound.json
sample these tests read); G2A wrote no act content and touched none of it. The integrator's
normal data sync copies the folder into game/datafiles.

## Changed files

- game/scripts/pp_battle_commands/pp_battle_commands.gml (TALK label to ACT)
- game/scripts/pp_battle_text/pp_battle_text.gml (ACT options door, freetype pick, prompt, scrolling window, mercy apply)
- game/scripts/pp_battle_director/pp_battle_director.gml (mercy max 100, plate tops, phase mercy trigger, Morgan transition flash and quip, pending sprite)
- game/scripts/pp_talk_live/pp_talk_live.gml (mercy clamp 100, phase sync on mercy)
- data/enemies/all.json and game/datafiles/enemies/all.json (Morgan phase 50 HP / 50 mercy with quip and transition_steps; spare hints MORE TALKS to MORE ACTS)
- data/schemas/enemies.schema.json (phase row gains mercy_at_or_above, quip, transition_steps)

## Docs and tests created

- knowledge/talk-2026-12-17/MERCY-SCALE.md
- knowledge/talk-2026-12-17/MANIFEST-G2A.md (this file)
- tests/test_talk_act_g2a.py

## Build dependency

pp_battle_act resolves team G3's scr_act_freetype_open by name at run time
(asset_get_index), so the project compiles before that script merges; the "Type..." entry
appears only in a build that carries it.
