"""Carries the bullet-hell-engine folder and its git history between two computers that share no network.

=== FOR CLAUDE ON THE OWNER'S PC: READ THIS FIRST ===

Only these notes and the code below them are for reading. In engine-update.py the long block of text after BUNDLE is the
packed git history; skip it.

WHY THIS FILE EXISTS
  The engine is developed by another Claude in an offline cloud workspace (Taiga). That workspace cannot reach
  github.com or this PC, and signing in there does not change that. This file is the only way work moves between the
  two, and the owner carries it by hand. Between computers that can reach GitHub, use git as usual.

    share.py            lives in bullet-hell-engine/ and packs that folder's commits
    engine-update.py    what share.py writes: the same script with the commits inside. Never edit it by hand

1. TAKING WORK IN
  In the game folder, the one that holds game/ and tools/:

    python engine-update.py             merges the commits into the current branch
    python engine-update.py --push      the same, then git push. Only when the owner wants it pushed

  It needs Python and git. It leaves uncommitted work alone, changes nothing if the merge is not clean, and is safe to run
  twice. Do not commit engine-update.py itself.

2. SENDING WORK BACK
  The workspace sees only what goes through this file, so:

    - Put every change meant for it inside bullet-hell-engine/ and commit it. Uncommitted work is refused.
    - Then, in the game folder:  python bullet-hell-engine/share.py
    - Ask the owner to upload the new engine-update.py to the workspace chat, and say in a sentence what is in it.

  Changes to the game itself do not travel. If the other side needs one, save it as a patch first:
    git diff HEAD -- game data tools > bullet-hell-engine/reports/game-changes.patch
  If both sides changed the same lines, whoever runs the file is told and nothing is changed. Merge by hand here, commit,
  and send again.

3. CHECKING THAT IT WORKS HERE AS WELL AS IT DOES THERE
  In the workspace, GameMaker was never available. The GML was run in Node and in a browser instead. So steps B and D below
  are the first time this code meets the real GameMaker, and they matter most. Do all of them. Do not stop at "it builds"
  or "it looks right".

  A. Python.   cd bullet-hell-engine, then:  python -m pytest -q -rs
               In the workspace: 124 passed, none skipped. Here a skip is fine only for a missing tool (Node, Playwright's
               Chromium, a C compiler), and its reason is printed. Install Node if you can: without it no GML is run.
               If the proof test says a pattern is not proven or has changed, the game's data here is newer than the
               workspace's copy. Run  python -m bhe prove  and report which patterns.

  B. The engine in GameMaker.   Build and run bullet-hell-engine/gamemaker/BulletEngineCheck.yyp with Igor, the way
               tools/run.ps1 builds the game, with BHE_AUTOCLOSE=1 in the environment. The log must hold the line
               "BHE RESULT: PASS, 36 of 36 runs". Each run compares a hash of the full state on every step, so one wrong bit
               fails it. On a FAIL the log names the run and the first step; in bullet-hell-engine,
               python -m bhe vectors  must leave git status clean, which tells a stale file from a real difference.

  C. Into the game.   Installing changes the game, so have the owner's go-ahead and a clean commit to return to.
               python bullet-hell-engine/gamemaker/install.py . --check     then the same without --check
               Run the game's own gates and tests before and after, and compare. The workspace saw no new failure. The two
               new rows in knowledge/CLEANROOM-REVIEW.md say pending: a person signs those. Never mark them reviewed.

  D. The engine inside the real game.   This is the real test. Delete any old bhe_dodge_*.json from the save folder
               (%LOCALAPPDATA%\\PrimordialParadox), then start the game with these set:
                 PP_BHE_LOG=1            writes every dodge: seed, inputs, and a state hash for each step
                 PP_FIGHT_TOUR=all       the game's own bot fights Morgan, the sailors and Percy, by spare and by kill
                 PP_MUTE=1
               e.g. tools/run.ps1 -NoBridge, which logs to build/last-igor.log. The tour ends with "PP fight tour: done";
               the game stays open, so close it.
               Every fight should report a result that is not "stuck". Then, in bullet-hell-engine:
                 python -m bhe logs "%LOCALAPPDATA%\\PrimordialParadox"
               (in PowerShell the folder is "$env:LOCALAPPDATA\\PrimordialParadox")
               Python replays each dodge and compares every hash. All must match. No files at all means the engine is not
               running in that build: check that pp_bhe_wire is in the .yyp.

  E. By hand, with the owner.   Ask them to play, and write down what they say:
                 - the Sniper (police_army_sniper, RED DOT): standing still, all 4 shots hit. Before, 2 did.
                 - Percy: smooth bullets, no stutter, hits only when the heart is really touched.
               For comparison,  python -m web  in bullet-hell-engine builds the browser version in out/web/game.html.

  Do not loosen a test, a tolerance or a recording to get a pass. A failure here is the finding the workspace needs.

4. REPORTING BACK
  Write bullet-hell-engine/reports/PC-REPORT.md: the GameMaker runtime version, the commit tested, and for each of A to E
  what ran, the exact result lines, and anything skipped and why. For a failure add the log excerpt, and for D the
  bhe_dodge file that did not match. Commit it and send it back as in 2.

=== END OF NOTES ===
"""

import base64
import os
import subprocess
import sys
import tempfile
from pathlib import Path

NAME = "bullet-hell-engine"
OUT, IN = "refs/engine/out", "refs/engine/in"
BUNDLE = ""         # engine-update.py has the history here, as base64


class ShareError(Exception):
    pass


def git(where, *args, ok=(0,)):
    done = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True, encoding="utf-8")
    if done.returncode not in ok:
        raise ShareError(f"git {' '.join(args[:3])} said:\n{(done.stderr or done.stdout).strip()}")
    return done.stdout.strip() if ok == (0,) else done


def top_of(folder):
    done = git(folder, "rev-parse", "--show-toplevel", ok=(0, 128))
    return Path(done.stdout.strip()).resolve() if done.returncode == 0 else None


def pack(engine, out):
    """Write engine-update.py for the engine folder as last committed."""
    engine = Path(engine).resolve()
    top = top_of(engine)
    if not top:
        raise ShareError(f"{engine} is not in a git repository")
    if git(engine, "status", "--porcelain", "--", "."):
        raise ShareError("there is uncommitted work in this folder. Commit it first, so it can travel")
    if top == engine:
        tip = git(engine, "rev-parse", "HEAD")
    else:       # part of the game's repository: its commits, cut down to this folder
        tip = git(top, "subtree", "split", f"--prefix={engine.relative_to(top).as_posix()}", "HEAD").split()[-1]
    git(top, "update-ref", OUT, tip)
    with tempfile.TemporaryDirectory() as tmp:
        bundle = Path(tmp) / "engine.bundle"
        git(top, "bundle", "create", str(bundle), OUT)
        data = base64.b64encode(bundle.read_bytes()).decode()
    source = Path(__file__).read_text(encoding="utf-8")
    lines = "\n".join(f'    "{data[i:i + 110]}"' for i in range(0, len(data), 110))
    source = source.replace('BUNDLE = ""  ', f"BUNDLE = (\n{lines}\n)  ", 1)
    out = Path(out)
    out.write_text(source, encoding="utf-8", newline="\n")
    return out, tip


def has(repo, old, new):
    return git(repo, "merge-base", "--is-ancestor", old, new, ok=(0, 1, 128)).returncode == 0


def take_into_own(engine):
    """bullet-hell-engine is a repository of its own."""
    if has(engine, IN, "HEAD"):
        return 0
    count = int(git(engine, "rev-list", "--count", f"HEAD..{IN}"))
    done = git(engine, "merge", "--no-edit", IN, ok=(0, 1, 2, 128))
    if done.returncode:
        git(engine, "merge", "--abort", ok=(0, 1, 128))
        raise ShareError(f"this work does not merge cleanly, so nothing was changed:\n{done.stdout}{done.stderr}")
    return count


def take_into_game(top, prefix):
    """bullet-hell-engine is, or becomes, a folder of the game's repository.

    The merge is made in a scratch worktree and the branch then moves forward to it, so uncommitted work elsewhere in
    the game is no obstacle and a merge that fails leaves no trace.
    """
    branch = git(top, "symbolic-ref", "--short", "HEAD")
    start = git(top, "rev-parse", "HEAD")
    there = git(top, "ls-tree", "-r", "--name-only", "HEAD", "--", prefix).splitlines()
    holder = [f for f in there if not f.endswith(".gitkeep")] == []       # only a placeholder, or nothing
    if not holder and has(top, IN, "HEAD"):
        return 0
    if git(top, "status", "--porcelain", "--untracked-files=all", "--", prefix):
        raise ShareError(f"{prefix} has files git does not know, or uncommitted work. Commit or move them first")
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "tree"
        git(top, "worktree", "add", "--detach", str(tree), start)
        try:
            if holder and there:        # subtree add wants the place empty
                git(tree, "rm", "-rq", "--", prefix)
                empty = git(tree, "commit-tree", git(tree, "write-tree"), "-p", start, "-m", f"Make room for {NAME}")
                git(tree, "reset", "-q", "--hard", empty)
            verb = "add" if holder else "merge"
            done = git(tree, "subtree", verb, f"--prefix={prefix}", git(top, "rev-parse", IN), "-m", f"Bring in {NAME}",
                       ok=(0, 1, 2, 128))
            if done.returncode:
                raise ShareError(f"this work does not merge cleanly, so nothing was changed:\n{done.stdout}{done.stderr}")
            end = git(tree, "rev-parse", "HEAD")
        finally:
            git(top, "worktree", "remove", "--force", str(tree), ok=(0, 1, 128))
    git(top, "merge", "--ff-only", "-q", end)
    count = int(git(top, "rev-list", "--count", f"{start}..{end}"))
    print(f"branch {branch} moved from {start[:7]} to {end[:7]}")
    return count


def take(game, push=False):
    game = Path(game).resolve()
    engine = game if game.name == NAME else game / NAME
    own = (engine / ".git").exists()
    top = engine if own else top_of(engine.parent)
    if not top:
        raise ShareError(f"{game} is not in a git repository. Run this in the game folder")
    if not own and engine.parent == top and not (top / "game").is_dir():
        raise ShareError(f"{top} does not look like the game: it has no game folder. Run this in the game folder")
    with tempfile.TemporaryDirectory() as tmp:
        bundle = Path(tmp) / "engine.bundle"
        bundle.write_bytes(base64.b64decode(BUNDLE))
        git(top, "fetch", "-q", str(bundle), f"+{OUT}:{IN}")
    count = take_into_own(engine) if own else take_into_game(top, engine.relative_to(top).as_posix())
    print(f"{count} commits brought in" if count else "already up to date")
    if push:
        done = git(top, "push", ok=(0, 1, 128))
        if done.returncode:
            raise ShareError(f"the work is in, but git push failed:\n{done.stderr.strip()}")
        print("pushed")
    elif count:
        print(f"to send it to GitHub: git -C \"{top}\" push")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return
    try:
        if BUNDLE:
            take(args[0] if args else os.getcwd(), push="--push" in sys.argv)
        else:
            out, tip = pack(Path(__file__).parent, args[0] if args else "engine-update.py")
            print(f"{out} ({out.stat().st_size // 1024} KB) holds the work up to {tip[:7]}. Copy it to the other computer's "
                  "game folder and run it there")
    except ShareError as err:
        sys.exit(f"stopped: {err}")


if __name__ == "__main__":
    main()
