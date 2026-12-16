# From here to the GameMaker build

Route 1 moves a pattern and needs no code change. Route 2 moves the engine.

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

`gamemaker/scripts/pp_bhe/pp_bhe.gml` is the engine, line for line. To put it under the game's dodge phase:

1. Add `pp_bhe` and `gamemaker/wire/pp_bhe_wire.gml` to the game as scripts.
2. In `pp_dodge_arena.gml` rename `pp_arena_new` to `pp_arena_new_float` and `pp_arena_step` to `pp_arena_step_float`.

Nothing else changes. Phases this engine cannot play yet, and phases with a speed multiplier, an analogue stick or a
slowed player, run the shipped code. `web/build.py` makes exactly these two edits to its own copy of the game, so
`python3 -m web` shows the result before the real project is touched.

First, check it in GameMaker itself: open `gamemaker/BulletEngineCheck.yyp` and press F5. It plays 24 recorded runs and
shows `BHE RESULT: PASS` or the first step that differs, then lets you play. With `BHE_AUTOCLOSE=1` set it closes by
itself, and the same line is in the Igor log. **This has not been run in GameMaker**, which is not available where it was
written. What has been done there: the `.gml` files were run as they are in Node, whose numbers are the same doubles, and
matched Python on every step of every supported pattern; and a GML parser found no errors in the project.

| Here | GML |
| --- | --- |
| `rng_seed`, `rng_next`, `rng_range`, `rng_int` | `pp_rng_new`, `pp_rng_next`, `pp_rng_range`, `pp_rng_int` |
| `compile_pattern`, `Event` | `pp_recipe_compile`, `pp_recipe_event` |
| `Arena.__init__`, `Arena.step` | `pp_arena_new` with `pp_recipe_begin`, `pp_arena_step` |
| `_move_marker`, `_emit`, `_origin`, `_spawn` | `pp_arena_move_marker`, `pp_recipe_step`, `pp_recipe_origin_point`, `pp_recipe_spawn` |
| `_fit_spawn`, `_move_hazards`, `_overlaps` | `pp_arena_fit_spawn`, `pp_arena_move_hazards`, `pp_arena_check_hit` |

Rules to keep when changing it:

- Python `a // b` is `floor(a / b)`, never `div`, which rounds negative numbers the other way.
- `isqrt(n)` is `floor(sqrt(n))`.
- A recipe decimal becomes a whole number with `floor(value * one + 0.5)`. GML `round` breaks ties differently.
- No value reaches 2^53, so GML doubles hold every step exactly. `tests/test_portability.py` enforces it.
- The hash is the first 16 hex digits of SHA-1 over `Arena.state_values()`: the first value written as `buffer_u32`,
  the rest as `buffer_s32`, byte aligned, then `buffer_sha1` over exactly the bytes written.
- Check another port by feeding it the `inputs` of each file in `golden/` (pairs of key mask and ticks; 1 left, 2 right,
  4 up, 8 down) and comparing `hashes`. At the first difference, `replay FILE --tick N` prints the state expected.

## How close the two are now

The GML moves in floats and this engine in 1/256 px, with the remainder carried. `tests/gml_reference.py` is a float
transcription of the GML, and `tests/test_gml_port.py` holds it to the game's real `pp_dodge_arena.gml`, run in Node, with
and without the aim fix. Over
3840 runs of every supported pattern (40 seeds, three ways of moving) the positions stay within 0.05 px, and every hit and
removal falls on the same tick except in 8 runs, where the GML's own decision was closer than 1/256 px.

## Aimed shots: fix the game too

As shipped, a group with `aim: at_marker` aimed the bullet's top-left corner at the player, so about half of all
directions missed a player who stood still, and it ignored the group's `spread`. This engine, its GML port and the browser
build now aim centre to centre and open the fan around that line. The real game needs the same fix:

    python bullet-hell-engine/gamemaker/fix_aim.py PATH_TO_GAME --check
    python bullet-hell-engine/gamemaker/fix_aim.py PATH_TO_GAME

It edits `pp_dodge_recipe.gml`, `tools/check_data.py` and `tools/sim_attack_fairness.py`, or nothing at all if any of them
is not as expected. It has not been run on the uploaded copy, which is reference only.

| Pattern | Enemy | Hits on a player who stands still, before and after |
| --- | --- | --- |
| `army_sniper_dots` | Sniper | 2, 4 |
| `army_car_gun` | Armoured Car | 2, 4 (and its 16 degree fan now opens) |
| `sig_ped_warden` | Ticket Warden | 2, 4 |
| `sig_ped_solent_student` | Meal Deal Kid | 2, 3 |
| `sig_police_pcso` | PCSO | 2, 3 |

`police_aimed_volley` (Armed Officer, Det Inspector) changes the same way, on the shipped code, because it uses `min_band`.

## Not simulated

Analogue stick angles, mercy-band speed multipliers, effects that slow the player, and drawing.
