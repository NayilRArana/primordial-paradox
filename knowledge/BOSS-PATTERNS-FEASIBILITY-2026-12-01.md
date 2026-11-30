# Boss pattern feasibility, 2026-12-01

Ember drafted each pattern as a spawn table; `tools/boss_feasibility.py` ran `check_data.simulate` at mercy bands 0 to 2 (exclusion radius 24, 900 step cap, speed ceiling) and a reachability dodge test (soul 4x4 at 2.0 and 1.5 px per frame from the arena centre; ASSUMED speed, engine constant not found). Up to 4 repair rounds with the failure fed back. Patterns that pass are in `knowledge/boss_patterns_proposed.json` in the `data/patterns/all.json` format; nothing was merged into data/ or GML.

MARKED FOR IMPLEMENTATION (best two, one per boss, scored by closeness of minimum reachable area to a fair-but-hard 45 percent then bullet count): morgan_cutlass_lanes, kronos_hourglass

| pattern | boss | attempts | passed | min reachable % | tight frames | spawns | peak (band 2) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| morgan_stamp_rain | morgan | 3 | yes | 32.18 | 0 | 40 | 15 |
| morgan_cutlass_lanes (MARKED) | morgan | 2 | yes | 49.5 | 0 | 180 | 36 |
| morgan_rum_ring | morgan | 6 | yes | 91.39 | 0 | 128 | 17 |
| kronos_sickle_arc | konrad | 2 | yes | 27.24 | 0 | 480 | 109 |
| kronos_hourglass (MARKED) | konrad | 5 | yes | 55.95 | 0 | 393 | 112 |
| kronos_generations | konrad | 3 | yes | 56.61 | 0 | 36 | 18 |

Existing patterns for comparison (same test): min reachable area 73 to 99 percent, 0 tight frames.
