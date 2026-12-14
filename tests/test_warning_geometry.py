"""Phase O 2026-12-13 items 1 and 2: the warning a player sees must be where the bullets go (Fire At Will), every pattern's
warnings are audited against the engine movement maths, and Grenade Out explodes into a blast that can hurt."""
import copy
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import audit_warnings as aw  # noqa: E402
import check_data as cd  # noqa: E402

PATS = {p["id"]: p for p in json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]}


def test_every_warning_in_every_pattern_announces_a_place_a_bullet_goes():
    bad = {pid: aw.warning_faults(p) for pid, p in PATS.items() if aw.warning_faults(p)}
    assert bad == {}, bad


def test_the_audit_catches_a_mismatched_warning():
    p = copy.deepcopy(PATS["army_squad_volley"])
    for fx in p["fx"]:
        if fx["kind"] == "column":
            fx["x"] += 60          # the old fault: the warning sits somewhere the bullets never go
    assert aw.warning_faults(p), "a column moved off its bullets must be reported"
    q = copy.deepcopy(PATS["army_squad_volley"])
    q["aim"] = "at_marker"
    assert any(f[0] == "aimed" for f in aw.warning_faults(q)), "a straight column on aimed bullets must be reported"


def test_fire_at_will_columns_are_derived_from_the_burst_frames():
    p = PATS["army_squad_volley"]
    assert p["aim"] == "fixed"
    cols = [f for f in p["fx"] if f["kind"] == "column"]
    bursts = p["frames"]
    assert len(cols) == len(bursts) == 4
    for col, fr in zip(cols, bursts):
        assert fr["angle"] == 90 and fr["spread"] == 0 and fr["origin"]["y"] + fr["size"] >= cd.ARENA_Y1
        ox, size = fr["origin"]["x"], fr["size"]
        assert col["x"] <= ox and col["x"] + col["w"] >= ox + size, "the column covers the whole bullet"
        assert col["w"] <= size + 8, "and is not wider than the bullet plus a small margin"
        assert 8 <= fr["at"] - col["at"] <= 30, "it lights shortly before the first bullet"
    # the bullets really travel down that column in the engine's maths
    for col, (at, size, path) in zip(cols, [h for h in aw.timeline(p) if h[0] in {b["at"] for b in bursts}]):
        xs = {round(x) for x, y in path}
        assert all(col["x"] <= x and x + size <= col["x"] + col["w"] for x in xs), (col, xs)


def test_grenade_out_explodes_into_a_blast_that_can_hurt():
    p = PATS["army_squad_grenades"]
    grenades = [f for f in p["frames"] if f.get("sprite") == "spr_pp_bul_grenade"]
    cores = [f for f in p["frames"] if f.get("sprite") == "spr_pp_bul_blast16"]
    fires = [f for f in p["frames"] if f.get("sprite") == "spr_pp_bul_blast32"]
    assert len(grenades) == len(cores) == len(fires) == 6
    haz = aw.timeline(p)
    by_spawn = {}
    for at, size, path in haz:
        by_spawn.setdefault((at, size), path)
    for g, c, f in zip(grenades, cores, fires):
        rest = by_spawn[(g["at"], 8)][g["life"] - 1]          # where the grenade is when it dies
        gx, gy = rest[0] + 4, rest[1] + 4
        assert c["at"] == g["at"] + g["life"] and f["at"] == c["at"] + 4, "the blast follows the grenade's last step"
        for fr in (c, f):
            assert abs(fr["origin"]["x"] + fr["size"] / 2 - gx) <= 1.5 and abs(fr["origin"]["y"] + fr["size"] / 2 - gy) <= 1.5, "centred on the grenade's resting point"
            assert fr["speed"] == 0 and fr["life"] <= 12, "a blast sits still and lasts a few steps"
        # a marker that walks into the fireball is hit by the engine's own rule (8 px marker, 2 px inset on both boxes)
        (fat, fsize, fpath) = next(h for h in haz if h[0] == f["at"] and h[1] == 32)
        hx, hy = fpath[0]
        mx = hx + 16 + 10                                  # marker centre 10 px right of the blast centre
        my = hy + 16
        hh, mh = 32 / 2 - 2, 8 / 2 - 2
        assert abs(hx + 16 - mx) < hh + mh and abs(hy + 16 - my) < hh + mh
        assert cd.ARENA_X1 <= hx + 16 <= cd.ARENA_X2 and cd.ARENA_Y1 <= hy + 16 <= cd.ARENA_Y2, "the blast is inside the arena"
    ring = [fx for fx in p["fx"] if fx["kind"] == "ring"]
    assert len(ring) == 6, "each blast has a closing ring warning at its own resting point"
    assert any(fx["kind"] == "flash" and fx["at"] == c["at"] for c in cores for fx in p["fx"])


def test_blast_sheets_follow_the_three_colour_rule_and_match_the_hazard_size():
    for name, size in (("spr_pp_bul_blast16", 16), ("spr_pp_bul_blast32", 32)):
        im = Image.open(ROOT / "game/sprites_src/bullets" / (name + ".png")).convert("RGBA")
        meta = json.loads((ROOT / "game/sprites_src/bullets" / (name + ".json")).read_text(encoding="utf-8"))
        assert im.size == (size * 2, size) and meta["frame_w"] == size and meta["frames"] == 2
        for ty in range(0, size, 8):
            for tx in range(0, size * 2, 8):
                cols = {im.getpixel((x, y))[:3] for x in range(tx, tx + 8) for y in range(ty, ty + 8) if im.getpixel((x, y))[3]}
                assert len(cols) <= 3, (name, tx, ty, cols)
        assert any(im.getpixel((x, y))[3] for x in range(size) for y in range(size)), "something is drawn"
