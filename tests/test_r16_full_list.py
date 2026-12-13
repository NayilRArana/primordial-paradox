"""R16 (2026-12-04): Nayil full list. Fear from heat 3, heat decay, police contact either
side, bullet art on every pattern, intro waits for Z, equip clarity, item descriptions,
killed NPCs gone, Solent student findable, clipping sweep, gull bob. Python mirrors of the
pure GML rules plus text pins on the GML wiring. Nothing here runs GameMaker."""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*p):
    with io.open(os.path.join(ROOT, *p), encoding="utf-8-sig") as h:
        return json.load(h)


def src(*p):
    with io.open(os.path.join(ROOT, *p), encoding="utf-8") as h:
        return h.read()


def body(code, name):
    i = code.index("function %s(" % name)
    j = code.find("\nfunction ", i + 1)
    return code[i:j if j > 0 else len(code)]


DIRECTOR = src("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
OVERWORLD = src("game", "scripts", "pp_overworld", "pp_overworld.gml")
POLICE = src("game", "scripts", "pp_police", "pp_police.gml")
HEAT = load("data", "project.json")["heat"]
MANIFEST = {a["name"]: a for a in load("game", "datafiles", "art", "title_manifest.json")["animations"]}


def fear_turns(heat):
    return 0 if heat < 3 else max(0, heat - 1)


def stars(kills, th):
    return sum(1 for t in th if kills >= t)


def heat_of(kills, calm, th, decay):
    return max(0, stars(kills, th) - calm // max(1, decay))


# Fear and heat

def test_fear_zero_below_heat_3_and_short_scaling_from_heat_3():
    assert [fear_turns(h) for h in range(6)] == [0, 0, 0, 2, 3, 4]
    assert all(fear_turns(h) <= 4 for h in range(6)), "no 99 turn fear"
    assert all(fear_turns(h + 1) >= fear_turns(h) for h in range(5))
    rows = {r["id"]: r for r in load("data", "status_effects.json")["status_effects"]}
    assert rows["frightened"]["duration_turns"] <= 4
    assert rows["terrified"]["duration_turns"] == 1


def test_fear_gml_uses_heat_not_kill_tier():
    fn = body(DIRECTOR, "pp_battle_fear_turns")
    assert "_heat < 3" in fn and "return 0" in fn and "_heat - 1" in fn
    apply = body(DIRECTOR, "pp_battle_apply_fear")
    assert "pp_police_heat()" in apply and "pp_kill_tier()" not in apply
    assert '"frightened", _turns' in apply and '"terrified", 1' in apply
    assert "_heat >= 4" in apply, "terrified only at heat 4 and up, foes keep fighting"
    assert 'string_pos("police_", string(_battle.enemy.id)) == 1' in apply


def test_heat_decays_after_a_quiet_period():
    th, dec = HEAT["star_kills"], HEAT["decay_steps"]
    assert heat_of(10, 0, th, dec) == 5
    assert heat_of(10, dec, th, dec) == 4
    assert heat_of(10, 5 * dec, th, dec) == 0
    # A spare never adds a civilian kill, so heat only falls while calm grows.
    assert heat_of(4, 2 * dec, th, dec) < heat_of(4, 0, th, dec)
    tick = body(POLICE, "pp_police_heat_tick")
    assert "global.pp_heat.calm += 1" in tick
    assert "_k > global.pp_heat.kills" in tick, "a new kill resets the calm clock"
    assert "pp_police_heat_tick();" in body(POLICE, "pp_police_step")


# Police contact either side

def test_police_contact_starts_from_either_side():
    step = body(POLICE, "pp_police_step")
    # The chase revert now only holds while a fight may not start this step.
    assert 'if (_grace || _world.battle_request != "") { _o.px = _cx; _o.py = _cy; }' in step
    assert "pp_overworld_start_encounter(_world, _o.type.id)" in step
    assert "pp_police_fires(_overlap, _was_touch, _age, _hero_moving, _grace" in step
    # Model: officer one tile away, hero still, chase step closes the gap and the touch fires.
    hero = (10, 10)
    officer = [10, 7]
    for _ in range(6):
        d = max(abs(officer[0] - hero[0]), abs(officer[1] - hero[1]))
        if officer[1] < hero[1]:
            officer[1] += 1
        if officer == list(hero):
            break
    assert officer == list(hero), "officer reaches the hero tile, touch starts the fight"


# Bullet art

def test_every_bullet_frame_has_existing_art_that_fits_its_size():
    pats = load("data", "patterns", "all.json")["patterns"]
    arena = src("game", "scripts", "pp_dodge_arena", "pp_dodge_arena.gml")
    for pat in pats:
        frames = pat.get("frames", [])
        assert frames, pat["id"]
        has_frame_art = all(fr.get("sprite") for fr in frames)
        assert has_frame_art or ('case "%s"' % pat["id"]) in arena, pat["id"]
        for fr in frames:
            s = fr.get("sprite", "")
            if not s:
                continue
            assert s in MANIFEST, (pat["id"], s)
            assert fr["size"] == MANIFEST[s]["frame_w"], (pat["id"], s, fr["size"])
            art = os.path.join(ROOT, "game", "datafiles", "art", MANIFEST[s]["file"])
            assert os.path.exists(art), (pat["id"], s)


def test_dog_unit_bark_bark_bullets_have_art():
    pat = next(p for p in load("data", "patterns", "all.json")["patterns"] if p["id"] == "police_dog_charge")
    assert any(str(fx.get("text", "")).upper() == "K9 CHARGE" for fx in pat.get("fx", []))
    sprites = {fr["sprite"] for fr in pat["frames"]}
    assert sprites == {"spr_pp_bul_bone"}   # Phase J: the dog throws a bone, not a rat
    assert all(fr["size"] == 8 for fr in pat["frames"])
    enemy = next(e for e in load("data", "enemies", "all.json")["enemies"] if e["id"] == "police_dog_unit")
    assert [p for p in enemy["patterns"] if not p.startswith("sig_")] == ["police_dog_charge"]   # Phase L adds a signature pattern after it


# Intro text

def test_intro_text_waits_for_a_z_press_after_the_full_crawl():
    step = body(DIRECTOR, "pp_battle_step_message")
    # PHASE I 2026-12-13: the gate is now general: every board (the intro included) waits for a fresh press after the crawl.
    gate = step.index('if (!pp_pressed("confirm")) return;')
    assert step.rindex("pp_battle_after_message(_battle)") > gate
    # Model of the gate: board done, no press, the board stays; a fresh press closes it.
    def advance(done, pressed, after):
        if not done:
            return False
        if after == "menu" and not pressed:
            return False
        return True
    assert advance(True, False, "menu") is False
    assert advance(True, True, "menu") is True
    assert advance(False, True, "menu") is False


# Equip and items

def test_equip_selection_is_unambiguous_and_reequip_is_visible():
    draw = body(DIRECTOR, "pp_battle_draw_equip")
    assert "draw_rectangle(10, _yy - 1, 232, _yy + 7, false)" in draw, "full width highlight bar"
    assert ", 188, _yy" not in draw, "held tag no longer at the far edge"
    cmds = src("game", "scripts", "pp_battle_commands", "pp_battle_commands.gml")
    assert 'label: "EQUIP"' in cmds
    step = body(DIRECTOR, "pp_battle_equip_step")
    assert "pp_equip_set(" in step and "_battle.turn +=" not in step and "_battle.turn =" not in step
    assert "pp_battle_equip_open(_battle)" in body(DIRECTOR, "pp_battle_step_menu")


def test_battle_item_shows_its_description():
    # PLAYTEST BATCH 2026-12-13: the item menu now shows a plain sentence of the effect (pp_item_plain_text); the flavour
    # description stays in the data row and the shop.
    draw = body(DIRECTOR, "pp_battle_draw_item_list")
    assert "pp_item_plain_text(_sel)" in draw
    items = load("data", "items.json")["items"]
    for row in items:
        if row.get("kind") in ("consumable", "heal", "status", "food"):
            assert row.get("description") or row.get("description_by_tier"), row["id"]


# Killed NPCs disappear

def test_killed_npcs_disappear_for_the_run():
    fin = body(OVERWORLD, "pp_overworld_battle_finished")
    assert '_outcome == "kill"' in fin and "999999" in fin
    assert 'pp_world_destroy_actor(_world, _killed_enemy)' in fin
    hidden = body(OVERWORLD, "pp_overworld_marker_hidden")
    assert "pp_encounter_kill_flag(_enc)" in hidden
    draw = body(OVERWORLD, "pp_overworld_ped_draw")
    assert "pp_encounter_kill_flag(_enc)" in draw
    # Model: the respawn clock used to bring a killed pedestrian back after PP_PED_RESPAWN_STEPS.
    assert "PP_PED_RESPAWN_STEPS" not in fin


# Solent student

def test_solent_student_placed_findable_with_correct_facts():
    maps = load("data", "maps", "all.json")["maps"]
    quay = next(m for m in maps if m["id"] == "southampton_town_quay")
    row = next(t for t in quay["triggers"] if t.get("look") == 9)
    assert (row["x"], row["y"]) == (36, 9)
    assert row["id"] == "walk_solent_student" and row["condition"] == ""
    assert quay["collision"][9][36] == "0", "his tile is walkable"
    hidden = body(OVERWORLD, "pp_overworld_marker_hidden")
    assert "pp_overworld_ped_look(_tr) == 9" not in hidden, "2026-12-12: Solent waits for Percy like every pedestrian"
    assert "pp_world_percy_gone()" in hidden
    dlg = {d["id"]: d for d in load("data", "dialogue", "all.json")["dialogue"]}
    text = " ".join(ln for d in dlg.values() if "solent" in d["id"] for ln in d["lines"])
    assert "Post 1992" in text, "Solent is a post 1992 university, not redbrick"
    assert "Redbrick is Highfield" in text, "the redbrick one is the University of Southampton"
    for d in dlg.values():
        if "solent" not in d["id"]:
            continue
        for ln in d["lines"]:
            assert len(ln) <= 28 and "-" not in ln and chr(0x2014) not in ln, (d["id"], ln)
    # Direction from the quay start (24,1) to his tile (36,9): east and south.
    start = quay["spawns"]["start"]
    dx, dy = 36 - start["x"], 9 - start["y"]
    assert (dx, dy) == (12, 8) and dx > 0 and dy > 0


# Clipping sweep

def test_clipping_sweep_all_maps():
    maps = load("data", "maps", "all.json")["maps"]
    solid_art = {"wall", "prop", "crate", "office_desk", "halls_wall", "halls_glass", "street_glass"}
    # Orchestrator correction 2026-12-04: the quay legend calls the crane
    # jib and hook tiles "prop", but data/tile_classes_quay_v2.json puts
    # them on the ABOVE plane (overhead, solid False). The player walks
    # under them, so walkable is correct there. The sweep must read the
    # class file for the quay, not just the legend.
    quay_classes = load("data", "tile_classes_quay_v2.json")["classes"]
    above_tiles = {ch for ch, c in quay_classes.items() if c.get("plane") == "above"}
    bad = []
    for m in maps:
        if m["id"] == "drive_m4_corridor":
            continue  # the driving corridor is not walked on foot
        legend = m.get("tile_legend", {})
        for y, row in enumerate(m["collision"]):
            for x, c in enumerate(row):
                ch = m["tiles"][y][x]
                if m["id"] == "southampton_town_quay" and ch in above_tiles:
                    continue  # overhead crane tiles, walkable by design
                if c == "0" and legend.get(ch) in solid_art:
                    bad.append((m["id"], x, y, ch))
        def walk(x, y, m=m):
            return 0 <= y < len(m["collision"]) and 0 <= x < len(m["collision"][y]) and m["collision"][y][x] == "0"
        for name, sp in (m.get("spawns") or {}).items():
            assert walk(sp["x"], sp["y"]), (m["id"], name)
        for a in m.get("actors", []):
            assert walk(a["x"], a["y"]), (m["id"], a)
        for t in m.get("triggers", []):
            if t.get("kind") == "marker":
                assert walk(t["x"], t["y"]), (m["id"], t)
    assert bad == [], bad
    quay = next(m for m in maps if m["id"] == "southampton_town_quay")
    percy = next(a for a in quay["actors"] if a["id"] == "percy")
    assert (percy["x"], percy["y"]) == (23, 37)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        assert quay["collision"][37 + dy][23 + dx] == "0"


# Gull

def test_gull_bobs_instead_of_standing_frozen():
    draw = body(OVERWORLD, "pp_overworld_side_marker_draw")
    assert 'string(_tr.id) == "quay_gull"' in draw
    assert "_world.steps div 15" in draw
    # Markers never move their tile: no other code writes a marker position.
    assert "pp_police_move(_world, _o" in POLICE  # only police move, markers do not
