"""Carry this folder and its git history between two computers in one small file.

On the computer that has new work:

    python bullet-hell-engine/share.py            writes engine-update.py into the current folder

Copy that file to the other computer, into the game folder, and run it there:

    python engine-update.py                       brings the work in as commits on the branch you are on
    python engine-update.py --push                the same, then git push

engine-update.py needs nothing but Python and git. It works where bullet-hell-engine is part of the game's repository,
where it is a repository of its own, and where it does not exist yet. Run it as often as you like: what is already there
is skipped. Your uncommitted work is not touched, and if something does not merge cleanly nothing is changed.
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
        sys.exit(__doc__)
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
