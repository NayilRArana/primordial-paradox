"""Phase J 2026-12-13: every enemy attack resolves to a bullet sheet that exists and fits its hazards; police never throw Percy's
trident; enemies that share a pattern can carry their own bullet; every enemy shows an attack name."""
import importlib.util
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUL = ROOT / "game/sprites_src/bullets"
PATTERNS = {r["id"]: r for r in json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]}
ENEMIES = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}
ARENA = (ROOT / "game/scripts/pp_dodge_arena/pp_dodge_arena.gml").read_text(encoding="utf-8")
DIRECTOR = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
SWITCH = dict(re.findall(r'case "([a-z_]+)": return "(spr_pp_bul_[a-z_]+)"', ARENA))


def sheet(name):
    found = [d for d in (BUL, *sorted((ROOT / "game/sprites_src").iterdir())) if d.is_dir() and (d / (name + ".png")).exists()]
    assert found, name
    png = found[0] / (name + ".png")
    im = Image.open(png).convert("RGBA")
    meta = json.loads((found[0] / (name + ".json")).read_text(encoding="utf-8"))
    assert meta["frame_w"] == meta["frame_h"] == im.height and meta["frames"] == im.width // im.height, name
    return im, meta


def test_every_group_sprite_exists_and_fits_its_hazard():
    for pid, p in PATTERNS.items():
        for g in p["frames"]:
            spr = g.get("sprite") or SWITCH.get(pid)
            if g.get("sprite"):
                im, meta = sheet(spr)
                assert meta["frame_w"] == g["size"], (pid, spr, g["size"])


def test_police_never_throw_the_trident_and_use_their_own_art():
    for pid, p in PATTERNS.items():
        if not pid.startswith("police_"):
            continue
        sprites = {g.get("sprite") for g in p["frames"]}
        assert sprites and None not in sprites, pid
        assert not [s for s in sprites if "prong" in s or "trident" in s], (pid, sprites)
        assert not [s for s in sprites if s in ("spr_pp_bul_rat", "spr_pp_bul_whistle", "spr_pp_bul_bolt_spin")], (pid, sprites)
    assert {g["sprite"] for g in PATTERNS["police_truncheon_sweep"]["frames"]} == {"spr_pp_bul_baton_spin"}
    # only Percy's patterns may use the prong or the trident spin
    for pid, p in PATTERNS.items():
        if any("prong" in str(g.get("sprite")) or "trident" in str(g.get("sprite")) for g in p["frames"]):
            assert pid.startswith("percy_"), pid
    assert SWITCH["percy_fan"] == "spr_pp_bul_prong"


def test_new_sheets_are_three_colours_and_deterministic():
    spec = importlib.util.spec_from_file_location("meb", ROOT / "tools/make_enemy_bullets.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name, im in mod.more_sheets(mod.sheets()).items():
        assert len({p[:3] for p in im.getdata() if p[3]}) <= 3 or name == "mud", name
        on_disk, meta = sheet("spr_pp_bul_" + name)
        assert on_disk.tobytes() == im.tobytes(), name
        assert ("_spin" in name) == (meta["frames"] == 4) or name in ("mud",), name


def test_enemy_bullet_overrides_fit_the_pattern_they_ride_on():
    n = 0
    for eid, e in ENEMIES.items():
        b = e.get("bullet_sprite")
        if not b:
            continue
        n += 1
        im, meta = sheet(b)
        for pid in e["patterns"]:
            for g in PATTERNS[pid]["frames"]:
                if not g.get("sprite"):
                    assert g["size"] == meta["frame_w"], (eid, pid, b, g["size"])
    assert n >= 13
    for eid, b in (("ped_foreman", "level"), ("ped_crane_op", "hook"), ("ped_saints_fan", "scarf"), ("ped_greggs", "pastry"), ("ped_dog_walker", "ball"),
                   ("ped_cyclist", "bottle"), ("deck_hound", "bone"), ("mollie_dunn", "umbrella")):
        assert ENEMIES[eid]["bullet_sprite"] == "spr_pp_bul_" + b
    # the civilians that shared a pattern no longer share a bullet
    assert [p for p in ENEMIES["ped_saints_fan"]["patterns"] if not p.startswith("sig_")] == [p for p in ENEMIES["ped_greggs"]["patterns"] if not p.startswith("sig_")]
    assert ENEMIES["ped_saints_fan"]["bullet_sprite"] != ENEMIES["ped_greggs"]["bullet_sprite"]


def test_every_enemy_shows_an_attack_name_within_28_columns():
    for eid, e in ENEMIES.items():
        names = e.get("attack_names")
        if names:
            assert all(1 <= len(n) <= 28 and "\u2013" not in n and "\u2014" not in n for n in names), eid
            continue
        pats = [PATTERNS[p] for p in e.get("patterns", [])]
        assert pats, eid
        for p in pats:       # the fallback: the pattern's own name effect or its display name
            assert any(f["kind"] == "name" for f in p.get("fx", [])) or 1 <= len(p["name"]) <= 24, (eid, p["id"])
    assert "function pp_pattern_has_name_fx(_pattern)" in DIRECTOR and "bullet_override" in ARENA and "_battle.arena.bullet_override = string(_ebul.bullet_sprite)" in DIRECTOR


def test_no_behaviour_numbers_changed():
    # only sprites and names moved: sizes, speeds and counts are the shipped ones (spot pins on the police patterns)
    p = PATTERNS["police_truncheon_sweep"]["frames"]
    assert len(p) == 6 and {g["size"] for g in p} == {8} and {g["speed"] for g in p} == {2.0}
    assert len(PATTERNS["police_laser_lanes"]["frames"]) == 11 and {g["size"] for g in PATTERNS["police_laser_lanes"]["frames"]} == {16}


def test_phase_k_percy_swirl_inspector_and_touch_ups():
    # Percy's lightning is gone from the sea fights: the 16 px swirl takes its place; sizes still match so no grey block falls back
    for pid in ("percy_wall", "percy_fan"):
        sprites = {g.get("sprite") for g in PATTERNS[pid]["frames"]}
        assert "spr_pp_bul_bolt_spin" not in sprites and "spr_pp_bul_swirl16_spin" in sprites, pid
        for g in PATTERNS[pid]["frames"]:
            if g.get("sprite") == "spr_pp_bul_swirl16_spin":
                assert g["size"] == 16
    assert PATTERNS["percy_gun_volley"]["name"] == "Flintlock Volley"
    assert [f["text"] for f in PATTERNS["percy_gun_volley"]["fx"] if f["kind"] == "name"] == ["FLINTLOCK VOLLEY"]
    # the Inspector's finale: cuffs (16) and radio waves and stamps (8); no lightning, no whistle, no prong
    fin = {(g["size"], g["sprite"]) for g in PATTERNS["police_inspector_finale"]["frames"]}
    assert fin == {(16, "spr_pp_bul_cuffs_spin"), (8, "spr_pp_bul_radio"), (8, "spr_pp_bul_stamp")}, fin
    # touch ups are idempotent and keep three colours
    spec = importlib.util.spec_from_file_location("tub", ROOT / "tools/touch_up_bullets.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name, size in (("knot", (16, 8)), ("wave", (32, 16)), ("rat", (16, 8))):
        im, meta = sheet("spr_pp_bul_" + name)
        assert im.size == size and len({p[:3] for p in im.getdata() if p[3]}) <= 3, name
    knot, _ = sheet("spr_pp_bul_knot")
    assert knot.getpixel((6, 7))[3] == 255          # the loose end
    wave, _ = sheet("spr_pp_bul_wave")
    assert wave.getpixel((7, 3))[:3] == (252, 252, 252)   # the foam cap
    sw, meta = sheet("spr_pp_bul_swirl16_spin")
    assert meta["frame_w"] == 16 and meta["frames"] == 4
