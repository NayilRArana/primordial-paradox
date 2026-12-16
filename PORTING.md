# From here to the GameMaker build

There are two routes. The first works today and needs no GML.

## Route 1: the pattern is data

This engine reads the game's recipe format, so a pattern moves across as JSON.

1. Copy the pattern object from `patterns/m1.json` into `patterns` in the game's `data/patterns/all.json`.
2. Name its id in an enemy row in `data/enemies/all.json`, for example `"patterns": ["m1_spread"]` on `navy_sailor`.
3. On the Windows PC: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/run.ps1`. It syncs the data, checks it,
   builds and launches. The Navy Sailor is the tutorial fight (`tutorial_sailors`).

`m1_spread` uses no random origin, so it looks the same on every seed and can be compared with
`python3 -m bhe play m1_spread` side by side.

Use the original checkout. The uploaded copy was scrubbed: `default`, `key` and `seed` are misspelled in the GML and the
tools, and map rows read `REDACTED`, so it neither compiles nor passes `check_data.py`.

## Route 2: the engine itself in GML

Only needed if the game should produce the same hashes. Not written yet. These functions line up:

| Here | GML |
| --- | --- |
| `rng_seed`, `rng_next`, `rng_range`, `rng_int` | `pp_rng_new`, `pp_rng_next`, `pp_rng_range`, `pp_rng_int` |
| `compile_pattern`, `Event` | `pp_recipe_compile`, `pp_recipe_event` |
| `Arena.__init__`, `Arena.step` | `pp_arena_new` with `pp_recipe_begin`, `pp_arena_step` |
| `_move_marker`, `_emit`, `_origin`, `_spawn` | `pp_arena_move_marker`, `pp_recipe_step`, `pp_recipe_origin_point`, `pp_recipe_spawn` |
| `_fit_spawn`, `_move_hazards`, `_overlaps` | `pp_arena_fit_spawn`, `pp_arena_move_hazards`, `pp_arena_check_hit` |

Rules for the port:

- Python `a // b` is `floor(a / b)`, never `div`, which rounds negative numbers the other way.
- `isqrt(n)` is `floor(sqrt(n))`.
- A recipe decimal becomes a whole number with `floor(value * one + 0.5)`. GML `round` breaks ties differently.
- No value reaches 2^53, so GML doubles hold every step exactly. `tests/test_portability.py` enforces it.
- The hash is the first 16 hex digits of SHA-1 over `Arena.state_values()`: the first value written as `buffer_u32`,
  the rest as `buffer_s32`, byte aligned, then `buffer_sha1` over exactly the bytes written.
- Check the port by feeding it the `inputs` of each file in `golden/` (pairs of key mask and ticks; 1 left, 2 right,
  4 up, 8 down) and comparing `hashes`. At the first difference, `replay FILE --tick N` prints the state expected.

## How close the two are now

The GML moves in floats and this engine in 1/256 px, with the remainder carried. `tests/gml_reference.py` is a float
transcription of the GML. Over 3840 runs of every supported pattern (40 seeds, three ways of moving, 3928 hits) the
positions stay within 0.05 px, and every hit and removal falls on the same tick except in 11 runs, where the GML's own
decision was closer than 1/256 px. The transcription was read from the source, not run in GameMaker; paths also agree
with the game's own `tools/check_data.py`.

## Kept as the GML has it, on purpose

- An aimed shot aims from the bullet's top-left corner, so from about half of all directions it misses a player who
  stands still.
- An aimed group ignores `spread`.

If either changes in the GML, change `_spawn` here in the same commit and record `golden/` again.

## Not simulated

Analogue stick angles, mercy-band speed multipliers, effects that slow the player, and drawing.
