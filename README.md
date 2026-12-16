# Bullet-hell engine

Runs Primordial Paradox dodge patterns outside GameMaker, in whole numbers, one fixed tick at a time, so a pattern can
be played, recorded, replayed exactly and (from a later milestone) proven fair before it enters the game.
Python 3.12 standard library only. The tests need pytest; numpy and z3 are not used.

## Milestone 1

| Part | Where |
| --- | --- |
| Whole-number maths, seeded random stream | `bhe/fixed.py` |
| Pattern loader: the game's recipe format, fixed and aimed groups, spread, delay, all origins | `bhe/recipe.py` |
| Fixed-tick arena: one player, bullets, collisions, 30-tick safety, state hash per tick | `bhe/arena.py` |
| Input recording and replay | `bhe/replay.py`, `bhe/bots.py` |
| Window to play and to watch replays (draws only) | `bhe/window.py` |
| Cost per tick | `bhe/bench.py` |
| Two sample patterns, four reference replays | `patterns/m1.json`, `golden/` |

Not in this milestone, and refused by name when a recipe uses them: `curve`, `accel`, `wobble`, `jitter_angle`,
`min_band`. `python3 -m bhe list ../data/patterns/all.json` shows which game patterns that leaves (28 of 73).
`max_concurrent` is range checked but not enforced, as in the GML.

## Use

    python3 -m pytest
    python3 -m bhe play m1_aimed                    # arrows or WASD; saved to out/last.json and replayed at the end
    python3 -m bhe watch out/last.json              # every tick checked against its recorded hash
    python3 -m bhe replay golden/aimed_clean.json   # the same check with no window
    python3 -m bhe replay golden/aimed_clean.json --tick 120    # the state behind one hash
    python3 -m bhe bench

`play`, `watch`, `record` and `replay` take `--patterns ../data/patterns/all.json` to use the game's own file.

How this reaches the game, and what a GML port must do: `PORTING.md`.
