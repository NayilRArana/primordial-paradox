# MERCY SCALE (team G2A, 2026-12-17)

Mercy is always out of 100, for every enemy. One function owns the conversion:
`pp_act_scale(value, old_max)` in `game/scripts/pp_battle_act/pp_battle_act.gml`, returning
`clamp(round(value / old_max * 100), -100, 100)`. `pp_act_old_max(_battle)` derives the old
maximum per encounter, in this order:

1. `encounter.talk.mercy_to_spare` when a talk block carries it (60 on every shipped row).
2. 100 when the encounter carries a `talk_mercy` table (percy, morgan_gate): those grants were
   already written against the 0..100 clamp `pp_talk_apply` always applied, so they scale
   unchanged.
3. `trust_to_spare * 20`, floored at 20: the old display maximum both enemy plates drew.
4. 60 as the default.

## Scaling table

old_max 60 (encounters with a talk block: mercy_to_spare 60, mercy_per_option 20):

| value | meaning | scaled |
|---|---|---|
| 60 | mercy_to_spare (threshold) | 100 |
| 20 | mercy_per_option, soften default | 33 |
| 5 | nudge effect delta | 8 |
| -10 | setback effect delta | -17 |

old_max 100 (talk_mercy tables, percy and morgan_gate; identity scaling):

| value | meaning | scaled |
|---|---|---|
| 50 | soften | 50 |
| 35 | nudge | 35 |
| 20 | setback (as written in data) | 20 |
| 35 | none | 35 |

Display and threshold logic (not grants, changed outright):

| old | new |
|---|---|
| HUD mercy_max from `talk_live.json` will.max | 100 always (`pp_act_mercy_max()`) |
| plate top `max(20, trust_to_spare * 20)` (60 at trust 3) | 100 on both plates |
| plate fill share of that top | the meter's own share of 100 |
| live answer clamp to will.max | clamp to 100 |

Unchanged on purpose: act file mercy values (already on the 100 meter by the ACT DATA
CONTRACT; clamped to -100..100 at load), the live will_delta clamp of -20..20 (the authored
row bound, not a meter maximum), and the SPARE gate itself (`pp_battle_spare_allowed` still
reads trust and hp percent, spec 07): what changed is the meter the gate's display promised,
not the gate.

Where the scaling runs: fallback conversion in `pp_act_options` (old talk options for an
enemy with no act file, scaled at load time) and the talk_mercy boost in `pp_talk_apply`.
Encounter data keeps its old numbers; the code converts them, so no data file needs a
matching edit and a grant found in data is always read through the one door.
