# From here to the GameMaker build

A pattern moves as data and needs no code change. The engine moves as two scripts.

Use the original checkout. The uploaded copy was scrubbed: `default`, `key` and `seed` are misspelled in the GML and the
tools, and map rows read `REDACTED`, so it neither compiles nor passes `check_data.py`.

## A pattern

Copy the pattern object from `patterns/m1.json` into `patterns` in the game's `data/patterns/all.json`, name its id in an
enemy row in `data/enemies/all.json`, run `python3 -m bhe prove`, and build with `tools/run.ps1`.

## The engine

    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME --check
    python bullet-hell-engine/gamemaker/install.py PATH_TO_GAME

This does four things, or nothing if a file is not as expected:

1. Adds the scripts `pp_bhe` (the engine, line for line) and `pp_bhe_wire` (its connection to the arena).
2. Renames `pp_arena_new` and `pp_arena_step` in `pp_dodge_arena.gml` to `..._float`, so the new script stands in for them.
3. Fixes aimed shots, in the GML and in the two Python simulators that mirror it.
4. Adds a row for each script to `knowledge/PROVENANCE.md`, and a `pending` row to `knowledge/CLEANROOM-REVIEW.md`. The
   checker prints pending rows by name until a person signs them.

`tools/run.ps1` then lists the scripts in the `.yyp` and builds. `--remove` undoes 1, 2 and 4. `web/build.py` runs the same
installer on its own copy, so the browser build shows the result first.

Every pattern, mercy band and status effect runs on the engine. Only an analogue stick held between two of the eight
directions moves a phase to the game's own code, from that step on.

First, check the engine in GameMaker itself: open `gamemaker/BulletEngineCheck.yyp` and press F5. It plays 36 recorded runs
and shows `BHE RESULT: PASS` or the first step that differs, then lets you play. With `BHE_AUTOCLOSE=1` set it closes by
itself, and the same line is in the Igor log. **This has not been run in GameMaker**, which is not available where it was
written. What has been done there: the `.gml` files were run as they are in Node, whose numbers are the same doubles, and
matched Python on every step of every pattern.

| Here | GML |
| --- | --- |
| `rng_seed`, `rng_next`, `rng_range`, `rng_int` | `pp_rng_new`, `pp_rng_next`, `pp_rng_range`, `pp_rng_int` |
| `compile_pattern`, `Event` | `pp_recipe_compile`, `pp_recipe_event` |
| `Arena.__init__`, `Arena.step` | `pp_arena_new` with `pp_recipe_begin`, `pp_arena_step` |
| `_move_marker`, `_emit`, `_origin`, `_spawn` | `pp_arena_move_marker`, `pp_recipe_step`, `pp_recipe_origin_point`, `pp_recipe_spawn` |
| `_fit_spawn`, `_move_hazards`, `_overlaps`, `Hazard.place` | `pp_arena_fit_spawn`, `pp_arena_move_hazards`, `pp_arena_check_hit`, `pp_arena_hazard_pos` |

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
and without the aim fix. Over 2748 runs of every pattern (three bands, three seeds, four ways of moving) the positions stay
within 0.05 px, and every hit and removal falls on the same tick except in 3 runs, where the GML's own decision was closer
than 1/256 px. A spawn asked for within a few pixels of the player can differ by more, because the game throws it 24 px out
along the line between them.

## Wobble does not do what the recipe says

`pp_arena_hazard_pos` passes degrees to `sin()`, which reads radians. So `period: 60` really swings about every 22 steps,
and `period: 10` jumps from side to side. `tools/sim_attack_fairness.py` uses the stated period, so it checks a motion the
game does not play. This engine does what the game does. Nine patterns wobble.

## Aimed shots

As shipped, a group with `aim: at_marker` aimed the bullet's top-left corner at the player, so about half of all
directions missed a player who stood still, and it ignored the group's `spread`. Now it aims centre to centre and opens
the fan around that line. `install.py` includes this; `gamemaker/fix_aim.py PATH_TO_GAME` makes only this change.

| Pattern | Enemy | Hits on a player who stands still, before and after |
| --- | --- | --- |
| `army_sniper_dots` | Sniper | 2, 4 |
| `army_car_gun` | Armoured Car | 2, 4 (and its 16 degree fan now opens) |
| `sig_ped_warden` | Ticket Warden | 2, 4 |
| `sig_ped_solent_student` | Meal Deal Kid | 2, 3 |
| `sig_police_pcso` | PCSO | 2, 3 |

`police_aimed_volley` (Armed Officer, Det Inspector) changes the same way.

## Not simulated

Analogue stick angles, and drawing.
