# Bullet-hell engine

Runs Primordial Paradox dodge patterns outside GameMaker, in whole numbers, one fixed tick at a time, so a pattern can
be played, recorded, replayed exactly and (from a later milestone) proven fair before it enters the game.
The engine is Python 3.12 standard library only. The tests need pytest, and use Node and Playwright's Chromium where they
are installed. numpy and z3 are not used.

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
| The same engine in GML, and a GameMaker project that checks it | `gamemaker/` |
| The real game in a browser with the engine wired in | `web/` |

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
    python3 -m web                                  # builds out/web/game.html; open it in a browser

`play`, `watch`, `record` and `replay` take `--patterns ../data/patterns/all.json` to use the game's own file.

## The browser build

`python3 -m web` compiles the game's own GML to JavaScript, packs its data and art, puts this engine under the dodge
phase and writes one page. Choose a fight and a pattern and press Start fight. "Save last dodge as a replay" gives a file
that `python3 -m bhe replay FILE` checks tick by tick (add `--patterns ../data/patterns/all.json` for a game pattern).

It is a test build and not GameMaker's web export. It has no sound, because the upload has no sound files. Saves end with
the page. Fights start from the ship, because the upload lost the tile rows of four other maps. Patterns marked * need
features Milestone 1 does not have, so they run on the game's own code. "Game as it was" plays the game from before the
aimed shot fix, for comparison.

How the engine reaches the GameMaker build: `PORTING.md`.
