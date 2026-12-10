"""Regression test for the verify-r3 Pine failure (Round 4, r4-pine).

test_r3_world.test_look_to_encounter_mapping_matches_the_authored_frame_order
failed on Pine with one FAILED while passing locally. Root cause: the test
read art/make_pedestrians.py, but pine_offload.py INCLUDE does not ship art/,
so the file is absent from the Pine zip. This test proves every path the
fixed test opens is inside the Pine INCLUDE set.
"""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The Pine zip INCLUDE list, copied from
# projects/arananet/pine/pine_offload.py at authoring time (2026-12-03).
# This test cannot read that file: it lives outside the repo and is absent
# from the Pine zip, which is exactly how the verify-r3 failure happened.
INCLUDE_DIRS = ["tests", "tools", "data", "specs", "knowledge", "assets",
                "output", "game", "pytest.ini", "pyproject.toml",
                "conftest.py", "README.md", "authoring",
                "ROADMAP-2026-10-22.md", "TITLE-COORD.md", "PROGRESS.md",
                "DEVLOG.md", "PLAN.md", "PLAN-V2-2026-10-21.md",
                "SUMMARY-FOR-NAYIL.md", "docs", "LICENSE", "CREDITS.md",
                "build/first_fight_talk_game.log"]

SHIPPED = ("tests/", "tools/", "data/", "specs/", "knowledge/", "assets/",
           "output/", "game/", "authoring/", "docs/")
SHIPPED_FILES = {"README.md", "ROADMAP-2026-10-22.md", "TITLE-COORD.md",
                 "PROGRESS.md", "DEVLOG.md", "PLAN.md", "PLAN-V2-2026-10-21.md",
                 "SUMMARY-FOR-NAYIL.md", "LICENSE", "CREDITS.md", "pytest.ini",
                 "pyproject.toml", "conftest.py"}


def _include_dirs():
    return INCLUDE_DIRS


def _reads_in(path):
    tree = ast.parse(Path(path).read_text(errors="ignore"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            v = node.value
            if "/" in v and (v.startswith(("art/", "game/", "data/", "tests/",
                                            "tools/", "output/", "knowledge/"))):
                out.add(v.split('"')[0].split("'")[0])
    return out


def test_pine_include_does_not_ship_art():
    dirs = _include_dirs()
    assert "art" not in dirs and "art/" not in dirs, dirs
    assert "game" in dirs and "data" in dirs and "tests" in dirs


def test_r3_world_reads_only_shipped_paths():
    reads = _reads_in(ROOT / "tests/test_r3_world.py")
    assert reads, "no reads found, the parse above must be wrong"
    for rel in reads:
        shipped = rel.startswith(SHIPPED) or rel in SHIPPED_FILES
        assert shipped, "%s is not inside the Pine INCLUDE set %r" % (rel, _include_dirs())


def test_old_art_read_is_gone_from_r3_world():
    src = (ROOT / "tests/test_r3_world.py").read_text(errors="ignore")
    assert 'ROOT / "art/' not in src and "ROOT / 'art/" not in src, "the unshipped read is back"
    assert "pp_overworld_ped_encounter_for_look" in src
