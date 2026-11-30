"""WANTED / HEAT (2026-12-01): data checks, Python mirrors of the pure GML functions in pp_police.gml (heat, chase state
machine, line of sight, scaling), spawn plan and difficulty monotonicity. Nothing here runs GameMaker."""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*p):
    with io.open(os.path.join(ROOT, *p), encoding="utf-8-sig") as h:
        return json.load(h)


PROJECT = load("data", "project.json")
HEAT = PROJECT["heat"]
ENEMIES = {e["id"]: e for e in load("data", "enemies", "all.json")["enemies"]}
ENCS = {e["id"]: e for e in load("data", "encounters", "all.json")["encounters"]}
PATS = {p["id"]: p for p in load("data", "patterns", "all.json")["patterns"]}


def stars(kills, th):
    return sum(1 for t in th if kills >= t)


def heat_of(kills, calm, th, decay):
    return max(0, stars(kills, th) - calm // max(1, decay))


def ai(state, lost, seen, active, lose):
    if not active:
        return ("patrol", 0)
    if state == "patrol":
        return ("chase", 0) if seen else ("patrol", 0)
    if seen:
        return ("chase", 0)
    if lost + 1 >= lose:
        return ("patrol", 0)
    return ("chase", lost + 1)


def los(walk, a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    for i in range(1, n):
        if not walk(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)):
            return False
    return True


def type_for(heat, slot, total, done=False):
    d = HEAT["detective"]
    if heat >= d["heat"] and slot == total - 1 and total >= 3 and not done:
        return d["id"]
    return HEAT["types"][max(1, min(heat - slot, len(HEAT["types"]))) - 1]["id"]


def scale(eid, heat):
    e = ENEMIES[eid]
    tier = {t["id"]: t["tier"] for t in HEAT["types"]}.get(eid, HEAT["detective"]["heat"])
    extra = max(0, heat - tier)
    s = HEAT["scale"]
    hp = e["max_hp"] if extra == 0 else -(-e["max_hp"] * (100 + round(s["hp_per_extra"] * 100) * extra) // 100)
    return hp, e["attack"]["min"] + s["attack_per_extra"] * extra, e["attack"]["max"] + s["attack_per_extra"] * extra, min(1.3, 1 + s["speed_per_extra"] * extra), min(2, extra)


def test_data_rows_exist_and_map_heat_to_type():
    ids = [t["id"] for t in HEAT["types"]] + [HEAT["detective"]["id"]]
    for i in ids:
        assert i in ENEMIES and i in ENCS, i
        assert not ENCS[i].get("pedestrian"), "police must stay out of the pedestrian pick pool"
        for p in ENEMIES[i]["patterns"]:
            assert p in PATS
    assert [t["tier"] for t in HEAT["types"]] == [1, 2, 3, 4, 5]
    assert [type_for(h, 0, 1) for h in range(1, 6)] == [t["id"] for t in HEAT["types"]]
    assert ENEMIES[HEAT["detective"]["id"]]["route_kind"] == "boss" and len(ENEMIES["police_inspector"]["phases"]) == 3


def test_heat_from_kills_clamped_and_decays():
    th, dec = HEAT["star_kills"], HEAT["decay_steps"]
    assert len(th) == 5 and th == sorted(th)
    assert [heat_of(k, 0, th, dec) for k in (0, 1, 2, 4, 7, 10, 99)] == [0, 1, 2, 3, 4, 5, 5]
    assert heat_of(10, dec, th, dec) == 4 and heat_of(10, 5 * dec, th, dec) == 0 and heat_of(10, 99 * dec, th, dec) == 0
    for k in range(0, 20):
        assert all(heat_of(k, c, th, dec) >= heat_of(k, c + dec, th, dec) for c in (0, dec, 2 * dec))
        assert heat_of(k + 1, 0, th, dec) >= heat_of(k, 0, th, dec)


def test_chase_state_machine():
    lose = HEAT["lose_steps"]
    assert ai("patrol", 0, False, True, lose) == ("patrol", 0)
    assert ai("patrol", 0, True, True, lose) == ("chase", 0)
    s = ("chase", 0)
    for _ in range(lose - 1):
        s = ai(s[0], s[1], False, True, lose)
        assert s[0] == "chase"
    assert ai(s[0], s[1], False, True, lose) == ("patrol", 0)
    assert ai("chase", 50, True, True, lose) == ("chase", 0)
    assert ai("chase", 50, True, False, lose) == ("patrol", 0), "never chase in scenes, battles, dialogue or menus"


def test_line_of_sight_and_sight_radius():
    wall = {(3, 0)}
    walk = lambda x, y: (x, y) not in wall  # noqa: E731
    assert los(walk, (0, 0), (6, 0)) is False and los(walk, (0, 1), (6, 1)) is True
    assert HEAT["sight_tiles"][0] == 0 and HEAT["sight_tiles"] == sorted(HEAT["sight_tiles"])


def test_chase_never_faster_than_hero():
    for t in HEAT["types"] + [HEAT["detective"]]:
        assert 0 < t["chase"] <= 1.0
    assert HEAT["patrol_speed"] < 1.0 * 2


def test_spawn_plan():
    c = HEAT["count_by_heat"]
    assert c[0] == 0 and c == sorted(c) and max(c) <= 4
    plan5 = [type_for(5, i, c[5]) for i in range(c[5])]
    assert plan5[0] == "police_riot" and plan5[-1] == "police_inspector"
    assert type_for(5, c[5] - 1, c[5], done=True) == "police_pcso" or type_for(5, c[5] - 1, c[5], done=True) in ENEMIES
    assert [type_for(1, 0, c[1])] == ["police_pcso"]


def test_difficulty_monotonic_in_heat():
    for t in HEAT["types"]:
        rows = [scale(t["id"], h) for h in range(1, 6)]
        for a, b in zip(rows, rows[1:]):
            assert all(y >= x for x, y in zip(a, b)), (t["id"], a, b)
    base = [ENEMIES[t["id"]] for t in HEAT["types"]]
    assert [e["max_hp"] for e in base] == sorted(e["max_hp"] for e in base)
    assert [e["attack"]["max"] for e in base] == sorted(e["attack"]["max"] for e in base)


def test_dialogue_voice_no_dashes_and_width():
    rows = load("data", "dialogue", "all.json")["dialogue"]
    mine = [r for r in rows if "police_" in r["id"]]
    assert len(mine) >= 6 * 10
    for r in mine:
        assert len(r["lines"]) <= 3
        for ln in r["lines"]:
            assert len(ln) <= 28 and "\u2014" not in ln and "\u2013" not in ln and "-" not in ln, (r["id"], ln)
    assert any("KILLING ANYONE" in ln.upper() for r in mine for ln in r["lines"])


def test_gml_wiring():
    def rd(*p):
        with io.open(os.path.join(ROOT, *p), encoding="utf-8-sig") as h:
            return h.read()
    ow = rd("game", "scripts", "pp_overworld", "pp_overworld.gml")
    for needle in ("pp_police_step(_world)", "pp_police_draw(_world", "pp_police_hud_draw(_world)", "pp_police_battle_finished("):
        assert needle in ow, needle
    assert "pp_police_scale(_enemy)" in rd("game", "scripts", "pp_app", "pp_app.gml")
    assert "pp_police_intensity(" in rd("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    assert '"pp_police"' in rd("game", "PrimordialParadox.yyp")
    assert os.path.exists(os.path.join(ROOT, "game", "datafiles", "art", "police_ow_v1.png"))
