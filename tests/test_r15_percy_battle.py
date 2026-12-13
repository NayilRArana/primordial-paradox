"""Percy party battle sheet tests (rewritten 2026-12-12, Nayil laptop playtest).

The model drawn R15 sheet (8 colours, different density) did not match Zander's Castlevania sheet. percy_battle.png is now
built by tools/make_percy_battle_cv.py from the same templates as zander_battle.png (art/make_cv_sprites_v9.py): same
24x32 slot, seven frames, one pixel outline, three colours, faces right. These tests pin what makes the two sheets match
and what keeps Percy himself (gold trident in every frame, the reserved Percy triple, his rigid epaulette torso).
"""
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "game/sprites_src/chars/percy_battle.png"
ZANDER = ROOT / "game/sprites_src/chars/zander_battle.png"
MIRROR = ROOT / "game/datafiles/art/percy_battle.png"

BLACK = (0, 0, 0)
BLUE = (0, 88, 248)
GOLD = (248, 184, 0)
# The sheets the old pipeline wired; none may come back.
OLD_SHA256 = {
    "f07830fb28aabbfea8dec3e3d61cb519a15aaeaa868df9b30e1c05946425386c",  # R15 lane 3 model drawn sheet
    "8f1e6d055673257b986f219fbb2cfe59fa58bf711918a91f945286a280fcca1b",
    "fda04c13b6caa588ff034e89d2766681d0ec8f65986d0b9f568120fbacb88165",
}


def sheet(path):
    return Image.open(path).convert("RGBA")


def frames(path=SRC):
    im = sheet(path)
    return [im.crop((i * 24, 0, i * 24 + 24, 32)) for i in range(7)]


def test_sheet_size_and_sidecar_match_zander():
    meta = json.loads((ROOT / "game/sprites_src/chars/percy_battle.json").read_text())
    zmeta = json.loads((ROOT / "game/sprites_src/chars/zander_battle.json").read_text())
    assert (meta["frame_w"], meta["frame_h"], meta["frames"]) == (24, 32, 7)
    assert meta == {**zmeta, "name": "percy_battle"}
    assert Image.open(SRC).size == Image.open(ZANDER).size == (168, 32)


def test_three_colours_like_zander_and_the_reserved_percy_triple():
    for path in (SRC, ZANDER):
        cols = {p[:3] for p in sheet(path).getdata() if p[3]}
        assert len(cols) == 3, (path.name, cols)
    assert {p[:3] for p in sheet(SRC).getdata() if p[3]} == {BLACK, BLUE, GOLD}


def test_every_frame_inside_its_slot_with_a_margin():
    for i, frame in enumerate(frames()):
        bbox = frame.getchannel("A").getbbox()
        assert bbox is not None, i
        assert bbox[0] >= 1 and bbox[2] <= 23, (i, bbox)


def test_same_frame_layout_and_feet_as_zander():
    # Same template: per frame the lowest inked row matches Zander's, so both stand on one baseline.
    for i, (p, z) in enumerate(zip(frames(), frames(ZANDER))):
        body = (0, 0, 17, 32)  # the planted trident's shaft runs to the bottom row, the body is columns 0..16
        assert p.crop(body).getchannel("A").getbbox()[3] == z.crop(body).getchannel("A").getbbox()[3], i
    # Same stride template below the torso: the leg rows (y >= 15) have the same inked columns outside the trident column.
    p0, z0 = frames()[0], frames(ZANDER)[0]
    for y in range(18, 31):
        pxs = {x for x in range(0, 17) if p0.getpixel((x, y))[3]}
        zxs = {x for x in range(0, 17) if z0.getpixel((x, y))[3]}
        assert pxs == zxs, y


def test_trident_in_every_frame():
    for i, frame in enumerate(frames()):
        px = frame.load()
        best = 0
        for x in range(24):
            run = 0
            for y in range(32):
                if px[x, y][3] and px[x, y][:3] == GOLD:
                    run += 1
                    best = max(best, run)
                else:
                    run = 0
        assert best >= 15, (i, best)
        counts = Counter(p[:3] for p in frame.getdata() if p[3])
        assert counts[BLUE] >= 60 and counts[BLACK] >= 60, (i, counts)


def test_palette_legality_nes_check():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    report = nes_check.check(sheet(SRC), "sprite", palette)
    assert report["ok"], nes_check.describe(report, "percy_battle")


def test_sheet_is_the_generator_output_and_not_an_old_sheet():
    spec = importlib.util.spec_from_file_location("mpb", ROOT / "tools/make_percy_battle_cv.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    built = mod.build(mod.load_cv())
    assert built.convert("RGBA").tobytes() == sheet(SRC).tobytes()
    assert hashlib.sha256(SRC.read_bytes()).hexdigest() not in OLD_SHA256
    if MIRROR.exists():  # game/datafiles is gitignored, mirrored by the build
        assert MIRROR.read_bytes() == SRC.read_bytes()
