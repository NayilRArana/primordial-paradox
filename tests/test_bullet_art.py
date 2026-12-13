"""Phase L 2026-12-13 item 5: no enemy throws a placeholder. Every group of every pattern an enemy can play resolves to a real sheet of the
hazard's size (group sprite, else the enemy row's bullet_sprite, else the pattern's sheet in pp_arena_bullet_sprite); none is a flat
filled block; the sheets made for the audit are real art (3 colours, not solid)."""
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "game/sprites_src"
PATTERNS = {r["id"]: r for r in json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]}
ENEMIES = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}
SWITCH = dict(re.findall(r'case "([a-z_]+)": return "(spr_pp_bul_[a-z_]+)"', (ROOT / "game/scripts/pp_dodge_arena/pp_dodge_arena.gml").read_text(encoding="utf-8")))


def find(name):
    for d in [p for p in SRC.iterdir() if p.is_dir()]:
        if (d / (name + ".png")).exists():
            return d / (name + ".png")
    return None


def pattern_enemies():
    used = {}
    for eid, e in ENEMIES.items():
        for pid in e["patterns"]:
            used.setdefault(pid, []).append(eid)
        for ph in e.get("phases", []) or []:
            for pid in ph.get("pattern_ids", []) or []:
                used.setdefault(pid, []).append(eid)
    return used


def test_no_group_falls_back_to_a_block():
    for pid, eids in pattern_enemies().items():
        if pid not in PATTERNS:
            continue
        for eid in eids:
            e = ENEMIES[eid]
            for g in PATTERNS[pid]["frames"]:
                name = g.get("sprite") or e.get("bullet_sprite") or SWITCH.get(pid)
                assert name, "block fallback: %s in %s for %s" % (g["size"], pid, eid)
                path = find(name)
                assert path, (pid, eid, name)
                assert Image.open(path).height == g["size"], ("size mismatch", pid, eid, name, g["size"])


def test_no_bullet_sheet_is_a_flat_block():
    for path in sorted((SRC / "bullets").glob("spr_pp_bul_*.png")):
        im = Image.open(path).convert("RGBA")
        px = [p for p in im.getdata() if p[3]]
        fill = len(px) / float(im.width * im.height)
        assert fill < 0.97, (path.name, "solid block", fill)
        assert len({p[:3] for p in px}) >= 2, (path.name, "one colour")


def test_the_audit_sheets_are_real_three_colour_art():
    for n in ("clipboard", "ball", "shield", "rung", "note", "flag", "ticket", "tray", "pint", "hourglass", "cutlass16_spin", "baton_spin", "bone",
              "siren", "torch", "level", "scarf", "pastry", "bottle", "hook", "confetti", "sponge", "umbrella", "chip", "mud", "thermos", "luggage"):
        im = Image.open(SRC / "bullets" / ("spr_pp_bul_%s.png" % n)).convert("RGBA")
        cols = {p[:3] for p in im.getdata() if p[3]}
        assert 2 <= len(cols) <= 3, (n, len(cols))


def test_the_two_boss_patterns_that_had_no_own_art_now_do():
    assert {g["sprite"] for g in PATTERNS["kronos_hourglass"]["frames"]} == {"spr_pp_bul_hourglass"}
    assert {g["sprite"] for g in PATTERNS["morgan_cutlass_lanes"]["frames"]} == {"spr_pp_bul_cutlass16_spin"}
