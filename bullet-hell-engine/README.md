# Bullet-hell engine

Runs Primordial Paradox dodge patterns in whole numbers, one fixed tick at a time, so a pattern can be played, recorded,
replayed exactly and proven dodgeable. The same engine exists in Python and in GML, and the two agree on every tick.

The engine is Python 3.12 standard library only. The tests need pytest, and use Node, Playwright's Chromium and a C
compiler where they are installed. numpy and z3 are not used.

## Milestone 1

| Part | Where |
| --- | --- |
| Whole-number maths, seeded random stream | `bhe/fixed.py` |
| Pattern loader: every field of the game's recipes, at every mercy band | `bhe/recipe.py` |
| Fixed-tick arena: player, bullets, collisions, 30-tick safety, state hash per tick | `bhe/arena.py` |
| Input recording and replay | `bhe/replay.py`, `bhe/bots.py` |
| Window to play and to watch replays | `bhe/window.py` |
| Proof that every attack can be dodged | `bhe/prove.py`, `proofs/dodges.json` |
| The engine in GML, a GameMaker project that checks it, an installer for the real game | `gamemaker/` |
| The real game in a browser with the engine in it | `web/` |
| Carrying the work between computers | `share.py`, `SHARING.md` |
| Cost per tick | `bhe/bench.py` |

## Use

    python3 -m pytest
    python3 -m web                                  # builds out/web/game.html; open it in a browser
    python3 -m bhe play m1_aimed                    # arrows or WASD; saved to out/last.json and replayed at the end
    python3 -m bhe watch out/last.json              # every tick checked against its recorded hash
    python3 -m bhe replay golden/aimed_clean.json   # the same check with no window
    python3 -m bhe replay golden/aimed_clean.json --tick 120    # the state behind one hash
    python3 -m bhe prove                            # prove what is new or changed
    python3 -m bhe prove --check --every-seed       # repeat the whole proof, about 6 minutes on 16 cores
    python3 -m bhe bench

`play`, `watch`, `record` and `replay` take `--patterns ../data/patterns/all.json` to use the game's own file.

## What is proven

An attack is a pattern at one mercy band and one speed. `bhe/attacks.py` works out every one the game can play from its
data: enemy lists, hp phases, TALK answers, mercy bands and police heat. That is 144 attacks over 73 patterns.

For each, `proofs/dodges.json` holds a way through that takes no hits:

- The player changes direction at most five times a second.
- The hit boxes stay at least 4 px apart, so the drawn bullet and player never touch.
- 135 attacks have no random spawns, so one recorded run is a complete proof. The tests replay all of them.
- 9 attacks have random spawns. For those a short book of plans covers all 4,294,967,296 seeds: for every seed at least
  one plan is clean. `bhe/all_seeds.c` checked each seed. The tests replay a sample through the engine.
- For the 135, there is also a way through at half speed, which is Tipsy or Drunk on its own.

What it does not say: that an attack is easy, that a player will see the way in time, or that every position can be
escaped from. It says a way exists from the start of the phase. For the 9 it is known once the seed is. Two slowing
effects together are below half speed and are not covered.

After editing a pattern run `python3 -m bhe prove`. It takes seconds, or a few minutes for one with random spawns, and
says so if it finds no way through. The tests fail until it has been run.

## The browser build

`python3 -m web` compiles the game's own GML to JavaScript, packs its data and art, installs this engine the way the real
game would, and writes one page. Choose a fight and a pattern and press Start fight. Autopilot plays the proven dodge.
"Save last dodge as a replay" gives a file that `python3 -m bhe replay FILE` checks tick by tick.

It is a test build and not GameMaker's web export. It has no sound, because the upload has no sound files. Saves end with
the page. Fights start from the ship, because the upload lost the tile rows of four other maps. "Game as it was" plays the
game from before the aimed shot fix, for comparison.

How the engine reaches the GameMaker build: `PORTING.md`. How the work reaches your PC and GitHub: `SHARING.md`.
