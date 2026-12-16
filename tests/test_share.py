"""Two computers and a GitHub, all in a temporary folder: work goes out, comes back, and nothing is lost."""

import shutil
import subprocess
import sys

import pytest

from helpers import ENGINE

pytestmark = pytest.mark.skipif(not shutil.which("git"), reason="git is not installed")


def git(where, *args):
    done = subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                          capture_output=True, text=True)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.strip()


def commit(repo, name, text, message):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    git(repo, "add", name)
    git(repo, "commit", "-qm", message)


def run(script, *args, cwd, ok=True):
    done = subprocess.run([sys.executable, "-B", str(script), *map(str, args)], cwd=cwd, capture_output=True, text=True)
    assert (done.returncode == 0) == ok, done.stdout + done.stderr
    return done.stdout + done.stderr


@pytest.fixture
def world(tmp_path, monkeypatch):
    """here: an engine repository. pc: the game with a placeholder folder, an uncommitted edit, and a GitHub remote."""
    for name in ("GIT_AUTHOR", "GIT_COMMITTER"):
        monkeypatch.setenv(f"{name}_NAME", "t")
        monkeypatch.setenv(f"{name}_EMAIL", "t@t")
    here = tmp_path / "here" / "bullet-hell-engine"
    here.mkdir(parents=True)
    git(here, "init", "-qb", "main")
    shutil.copy(ENGINE / "share.py", here)
    commit(here, "share.py", (ENGINE / "share.py").read_text(encoding="utf-8"), "engine 1")
    commit(here, "a.txt", "one\n", "engine 2")
    hub = tmp_path / "hub.git"
    git(tmp_path, "init", "-qb", "main", "--bare", str(hub))
    pc = tmp_path / "pc"
    pc.mkdir()
    git(pc, "init", "-qb", "main")
    commit(pc, "game/x.gml", "x\n", "game 1")
    commit(pc, "bullet-hell-engine/.gitkeep", "", "placeholder")
    git(pc, "remote", "add", "origin", str(hub))
    git(pc, "push", "-qu", "origin", "main")
    (pc / "game" / "x.gml").write_text("work in progress\n")
    return here, pc, hub


def send(repo_engine, to):
    run(repo_engine / "share.py", to / "engine-update.py", cwd=to)
    return to / "engine-update.py"


def test_there_and_back_and_to_github(world):
    here, pc, hub = world
    update = send(here, pc)
    assert "pushed" in run(update, "--push", cwd=pc)
    engine = pc / "bullet-hell-engine"
    assert (engine / "a.txt").read_text() == "one\n" and not (engine / ".gitkeep").exists()
    assert (pc / "game/x.gml").read_text() == "work in progress\n"              # uncommitted work is where it was
    assert git(hub, "show", "main:bullet-hell-engine/a.txt") == "one"
    assert "engine 1" in git(hub, "log", "--format=%s", "main")                 # with its history
    assert "already up to date" in run(update, cwd=pc)

    commit(pc, "bullet-hell-engine/b.txt", "from the pc\n", "pc work on the engine")
    commit(pc, "game/y.gml", "y\n", "pc work on the game")
    commit(here, "a.txt", "two\n", "engine 3")                                  # both sides have moved on
    back = send(engine, here.parent)
    run(back, cwd=here.parent)
    assert (here / "b.txt").read_text() == "from the pc\n" and (here / "a.txt").read_text() == "two\n"
    assert not (here / "game").exists() and "pc work on the game" not in git(here, "log", "--format=%s")

    run(send(here, pc), "--push", cwd=pc)
    assert git(hub, "show", "main:bullet-hell-engine/a.txt") == "two"
    assert git(hub, "show", "main:bullet-hell-engine/b.txt") == "from the pc"
    assert (pc / "game/x.gml").read_text() == "work in progress\n"


def test_a_conflict_changes_nothing(world):
    here, pc, _ = world
    run(send(here, pc), cwd=pc)
    commit(pc, "bullet-hell-engine/a.txt", "pc version\n", "pc")
    commit(here, "a.txt", "here version\n", "here")
    before = git(pc, "rev-parse", "HEAD")
    assert "does not merge cleanly, so nothing was changed" in run(send(here, pc), cwd=pc, ok=False)
    assert git(pc, "rev-parse", "HEAD") == before and git(pc, "worktree", "list").count("\n") == 0
    assert (pc / "bullet-hell-engine/a.txt").read_text() == "pc version\n"
    back = send(pc / "bullet-hell-engine", here.parent)
    assert "nothing was changed" in run(back, cwd=here.parent, ok=False)
    assert (here / "a.txt").read_text() == "here version\n" and git(here, "status", "--porcelain") == ""


def test_uncommitted_engine_work_is_never_left_behind_or_overwritten(world):
    here, pc, _ = world
    (here / "new.txt").write_text("not committed")
    assert "uncommitted work" in run(here / "share.py", cwd=pc, ok=False)
    (here / "new.txt").unlink()
    update = send(here, pc)
    (pc / "bullet-hell-engine/mine.txt").write_text("mine")
    assert "Commit or move them first" in run(update, cwd=pc, ok=False)
    assert (pc / "bullet-hell-engine/mine.txt").read_text() == "mine"


def test_a_game_inside_a_bigger_repository(world, tmp_path):
    here, _, _ = world
    mono = tmp_path / "mono"
    game = mono / "projects" / "pp"
    game.mkdir(parents=True)
    git(mono, "init", "-qb", "main")
    commit(mono, "projects/pp/game/x.gml", "x\n", "mono")
    run(send(here, game), cwd=game)
    assert (game / "bullet-hell-engine/a.txt").read_text() == "one\n"
    commit(mono, "projects/pp/bullet-hell-engine/c.txt", "c\n", "mono work")
    run(send(game / "bullet-hell-engine", here.parent), cwd=here.parent)
    assert (here / "c.txt").read_text() == "c\n"


def test_the_wrong_folder_is_refused(world, tmp_path):
    here, _, _ = world
    other = tmp_path / "other"
    other.mkdir()
    update = send(here, other)
    assert "not in a git repository" in run(update, cwd=other, ok=False)
    git(other, "init", "-qb", "main")
    commit(other, "readme", "r", "r")
    assert "does not look like the game" in run(update, cwd=other, ok=False)
