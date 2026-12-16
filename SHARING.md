# Sharing between computers and GitHub

`share.py` puts this folder and its whole git history in one file, `engine-update.py`. Run on the other computer, that
file merges the work into the repository there. It needs only Python and git.

## Bringing work to your PC, and on to GitHub

1. Copy `engine-update.py` into your game folder (the one that holds `game` and `tools`).
2. There, run:

       python engine-update.py --push

The work arrives as commits under `bullet-hell-engine/` on the branch you are on, and is pushed to that repository's
GitHub remote. Leave out `--push` to look first. After that, any computer that pulls from GitHub has it.

Your uncommitted work is left alone. If something does not merge cleanly, nothing is changed and it says so. Running it
again is harmless.

## Sending work back

Commit on the PC as usual, then in the game folder run:

    python bullet-hell-engine/share.py

and give the new `engine-update.py` to the other side. Only this folder and its history travel, not the game.

The top of `engine-update.py` holds instructions for Claude on the PC: how to sync both ways, how to test the engine in
the real GameMaker build, and how to report back.

The computer this engine was written on cannot reach github.com at all, so signing in there does not help. That is the
only reason for the file: between computers that can reach GitHub, use `git push` and `git pull`.

## Checking a running game

With `PP_BHE_LOG=1` in the environment the game writes every dodge to its save folder. Then

    python -m bhe logs "%LOCALAPPDATA%\PrimordialParadox"

in this folder replays each one in Python and compares every step.

## Into the game

    python bullet-hell-engine/gamemaker/install.py . --check
    python bullet-hell-engine/gamemaker/install.py .
    powershell -NoProfile -ExecutionPolicy Bypass -File tools/run.ps1

The first says what would change, the second changes it, the third builds and runs. `--remove` takes it out again.

`tools/git_split.py --build` deletes the game's `.git` folder and writes a new history. Push before running it.
