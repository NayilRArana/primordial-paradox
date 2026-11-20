"""ART-REPRO-TITLE (card t_a5e0d631): the title and UI art tools reproduce their committed PNGs.

What this holds down, and why it is one test and not a habit
-----------------------------------------------------------
A generator that no longer draws the sheet in the tree is invisible: every checker in this project reads
the PNGs, so a stale tree passes all of them and the next rebuild quietly ships pixels nobody chose. That
is the finding this card came from (knowledge/HACKATHON-AUDIT-2026-10-22.md item 4).

So the test rebuilds the art in a directory of its own and compares bytes:

  1. copy data, assets/fonts and the art the passes read (game/sprites_src/{title,ui}) into a temp root;
  2. delete every PNG in that copy, so nothing on disk can be mistaken for a rebuild;
  3. run tools/art/rebuild_title.py into it, which is the one documented order;
  4. ask for every committed sheet back, byte for byte, and fail naming each one that is missing or
     different.

Two deliberate exclusions, both decided and both named here so the next reader does not "fix" them:
  * output/nes_title_frame.png is NOT compared. No tool writes the committed bytes: scene_palette.py
    `frame` writes a background-only composite, while the committed frame is the opaque 11 colour frame
    with sprites in it. knowledge/PALETTE-GATE-DECISIONS-2026-10-22.md section 2 froze it and the palette
    tests read it as a reading. It is an input to the tests, not an output of the art tools.
  * output/env_ship_preview.png, output/render2_demo_preview.png and output/sfx_preview_3x.png belong to
    other cards and other generators, so this order does not draw them.

The 45 second cost is the point: the failure this pins is the one no checker can see.

Run: python -m pytest tests/test_title_rebuild.py -q
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable or "python"
REBUILD = os.path.join(ROOT, "tools", "art", "rebuild_title.py")

# Every committed sheet in this card's area is asked for. The three directories are the whole scope.
COMPARED_DIRS = (("game", "sprites_src", "title"), ("game", "sprites_src", "ui"))
COMPARED_OUTPUT = ("nes_ui_preview.png", "title_ui_preview.png", "ts2_world_preview.png",
                   "ts2_bigben_preview.png")
# Named above, and not an accident of a missing list entry.
FROZEN = ("nes_title_frame.png",)


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def committed_sheets():
    """The committed PNGs this order must reproduce, relative to the repo root."""
    out = []
    for parts in COMPARED_DIRS:
        directory = os.path.join(ROOT, *parts)
        for dirpath, _dirs, files in os.walk(directory):
            for name in sorted(files):
                if name.endswith(".png"):
                    full = os.path.join(dirpath, name)
                    out.append(os.path.relpath(full, ROOT))
    for name in COMPARED_OUTPUT:
        full = os.path.join(ROOT, "output", name)
        if os.path.isfile(full):
            out.append(os.path.join("output", name))
    return sorted(out)


@pytest.fixture(scope="module")
def rebuilt(tmp_path_factory):
    """A private root with every scoped sheet deleted and then drawn by the documented order."""
    root = tmp_path_factory.mktemp("title_rebuild")
    for name in ("data", "assets"):
        source = os.path.join(ROOT, name)
        if os.path.isdir(source):
            shutil.copytree(source, root / name)
    os.makedirs(root / "output", exist_ok=True)
    for parts in COMPARED_DIRS:
        source = os.path.join(ROOT, *parts)
        target = root.joinpath(*parts)
        # Sidecars and subdirectories are copied; the PNGs are deliberately NOT, so the rebuild has to
        # produce them. game/sprites_src/ui has a screens/ subdirectory, which is why this walks.
        for dirpath, _dirs, files in os.walk(source):
            rel = os.path.relpath(dirpath, source)
            out_dir = target if rel == "." else target / rel
            os.makedirs(out_dir, exist_ok=True)
            for name in files:
                if name.endswith(".png"):
                    continue
                shutil.copy2(os.path.join(dirpath, name), out_dir / name)
    result = subprocess.run([PY, REBUILD, "--root", str(root), "--tools", ROOT],
                            cwd=ROOT, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert result.returncode == 0, result.stdout + result.stderr
    return root


@pytest.mark.host_png_bytes
def test_every_committed_title_and_ui_sheet_is_reproduced_byte_for_byte(rebuilt):
    """The card's check, as a pin: delete the committed art, rebuild it, get the same bytes back."""
    wanted = committed_sheets()
    assert wanted, "no committed sheets found, so this test would pass by measuring nothing"
    missing, different = [], []
    for rel in wanted:
        built = os.path.join(str(rebuilt), *rel.split(os.sep))
        if not os.path.isfile(built):
            missing.append(rel)
        elif sha256(built) != sha256(os.path.join(ROOT, rel)):
            different.append(rel)
    assert not missing, (
        "%d committed sheet(s) were not rebuilt by tools/art/rebuild_title.py, so no tool in the order draws "
        "them: %s" % (len(missing), ", ".join(missing)))
    assert not different, (
        "%d committed sheet(s) rebuild to different bytes, so the pair disagrees and a rebuild would change "
        "pixels nobody chose: %s" % (len(different), ", ".join(different)))


def test_the_frozen_frame_is_not_in_the_compared_set():
    """The exclusion above is a decision, so a later list edit cannot quietly start comparing it."""
    for name in FROZEN:
        assert name not in [os.path.basename(rel) for rel in committed_sheets()]
    assert "nes_title_frame.png" in os.listdir(os.path.join(ROOT, "output"))


def test_the_order_ends_with_the_palette_pass():
    """The fade twins are post-pass derivatives, so the pass that lifts them has to be the last line."""
    sys.path.insert(0, os.path.dirname(REBUILD))
    import rebuild_title  # noqa: E402  (the order is data, and this is the only reader that checks its shape)

    pairs = [(entry[0], entry[1]) for entry in rebuild_title.ORDER]
    assert len(set(pairs)) == len(pairs), "the same command appears twice in the order"
    assert pairs[-1] == (("tools/art/scene_palette.py",), ("apply", "--scene", "title"))
    # The font is an input to make_title_world, so that file is legitimately in the order twice: once to seed
    # the font, once to draw the window and the preview after the world exists.
    scripts = [entry[0][0] for entry in rebuild_title.ORDER]
    assert scripts.count("tools/art/make_title_ui.py") == 2
    assert scripts.index("tools/art/make_title_ui.py") == 0
