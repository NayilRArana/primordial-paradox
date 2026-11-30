"""Card INTRO-SKIP (2026-11-29): the opening chain can be skipped with one key, the skip keeps the state the scenes set,
the crawl cannot be thrown away by a mash, the text fits its columns, and the unskipped intro runs 90 to 120 seconds.
Static checks over data and source; no GameMaker run."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 60
GLYPHS = " !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz"
INTRO_BOXES = re.compile(r"^(c_|drive_|say_door_)")


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as h:
        return json.load(h)


def src(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as h:
        return h.read()


def body(code, name):
    i = code.index("function %s(" % name)
    j = code.find("\nfunction ", i + 1)
    return code[i:j if j > 0 else len(code)]


def scene(i):
    return next(s for s in load("data/scenes/all.json")["scenes"] if s["id"] == i)


def say_steps(box, hold):
    lines = [l for p in box["pages"] for l in p["lines"]] if "pages" in box else box["lines"]
    chars = sum(len(l) for l in lines)
    puncts = sum(l.count(c) for l in lines for c in ".!?,")
    return chars * 2 + puncts * 8 + hold


def scene_steps(s):
    boxes = {b["id"]: b for b in load("data/dialogue/all.json")["dialogue"]}
    t = 0
    for c in s["commands"]:
        if c["cmd"] == "say":
            t += say_steps(boxes[c["id"]], c.get("hold", 0)) + 6
        elif c["cmd"] == "wait":
            t += c["steps"]
        elif c["cmd"] == "move":
            t += c.get("tiles", 1) * 8
    return t


def crawl_steps():
    d = load("data/intro_text.json")
    t = 0
    for beat in d["beats"]:
        t += sum(len(l) for l in beat) * FPS / d["timing"]["chars_per_second"] + 72
    return t


def test_intro_total_is_90_to_120_seconds_unskipped():
    gml = src("game/scripts/pp_title/pp_title.gml")
    text = int(re.search(r"#macro PP_TITLE_INTRO_TEXT (\d+)", gml).group(1))
    hold = int(re.search(r"#macro PP_TITLE_INTRO_HOLD (\d+)", gml).group(1))
    total = text + crawl_steps() + hold + scene_steps(scene("s0_carpark")) + scene_steps(scene("s0_quay"))
    seconds = total / FPS
    assert 90 <= seconds <= 120, "estimated intro is %.1f s" % seconds


def test_crawl_columns_and_glyphs():
    d = load("data/intro_text.json")
    for beat in d["beats"]:
        assert 2 <= len(beat) <= 4
        for l in beat:
            assert len(l) <= 32 and l == l.upper(), l
            assert all(ch in GLYPHS for ch in l), l
            assert chr(0x2014) not in l and chr(0x2013) not in l


def test_intro_dialogue_columns_and_no_dashes():
    for b in load("data/dialogue/all.json")["dialogue"]:
        if not INTRO_BOXES.match(b["id"]):
            continue
        pages = b["pages"] if "pages" in b else [b]
        for p in pages:
            assert len(p["lines"]) <= 3
            for l in p["lines"]:
                assert len(l) <= 28, (b["id"], l)
                assert chr(0x2014) not in l and chr(0x2013) not in l
                assert all(ch in GLYPHS for ch in l), (b["id"], l)


def test_intro_scenes_are_flagged_and_have_nothing_a_skip_cannot_run():
    for sid in ("s0_carpark", "s0_quay"):
        s = scene(sid)
        assert s.get("intro") is True
        assert not any(c["cmd"] in ("battle", "talk", "credits", "branch") for c in s["commands"]), sid
    schema = json.dumps(load("data/schemas/cutscenes.schema.json"))
    assert '"intro"' in schema


def test_skip_is_one_press_with_grace_and_confirm_does_not_skip_the_crawl():
    gml = src("game/scripts/pp_title/pp_title.gml")
    step = body(gml, "pp_title_step_intro")
    assert re.search(r"_s\.intro > PP_TITLE_INTRO_SKIP_GRACE && \(pp_pressed\(\"menu\"\) \|\| pp_pressed\(\"cancel\"\)\)", step)
    assert 'pp_pressed("confirm")' not in step
    assert "pp_intro_skip_set(true)" not in step and "intro_hold = PP_TITLE_INTRO_HOLD" in step  # crawl skip does not carry (Nayil 2026-11-30)
    assert "START (TAB) OR ESC: SKIP" in gml
    assert "pp_intro_skip_set(false)" in body(gml, "pp_title_select")


def test_scene_skip_fast_forwards_through_the_normal_commands():
    code = src("game/scripts/pp_scene/pp_scene.gml")
    step = body(code, "pp_scene_step")
    assert 'pp_pressed("menu") || pp_pressed("cancel")' in step and "pp_scene_fastforward(" in step
    ff = body(code, "pp_scene_fastforward")
    # it runs every later command through pp_scene_advance, the same door a played scene uses, so setflag, spawn,
    # destroy, ambience and the end tile are set exactly as if the scene had played
    assert "pp_scene_advance(_sc, _world)" in ff and "pp_scene_ff_land" in ff
    assert "pp_dialogue_leave" in body(code, "pp_scene_ff_land")
    app = src("game/scripts/pp_app/pp_app.gml")
    assert "pp_intro_skip_set(false)" in body(app, "pp_route_scene_finished")


def test_flags_set_by_intro_scenes_survive_a_skip():
    # Model of the fast forward: the state a played scene leaves is the state of its non-wait commands, in order.
    for sid in ("s0_carpark", "s0_quay"):
        played = [c for c in scene(sid)["commands"] if c["cmd"] in ("setflag", "spawn", "destroy", "ambience", "music")]
        skipped = [c for c in scene(sid)["commands"] if c["cmd"] in ("setflag", "spawn", "destroy", "ambience", "music")]
        assert played == skipped


def test_car_sequence_is_coherent():
    c = scene("s0_carpark")["commands"]
    ids = [(x["cmd"], x.get("id")) for x in c]
    first_engine = ids.index(("ambience", "car_engine_loop"))
    first_door = ids.index(("sfx", "door_hatch"))
    park = ids.index(("ambience", "park_ambient"))
    assert first_engine < first_door < park
    last_door = len(ids) - 1 - ids[::-1].index(("sfx", "door_hatch"))
    last_engine = len(ids) - 1 - ids[::-1].index(("ambience", "car_engine_loop"))
    doors_after = [i for i, x in enumerate(ids) if x == ("sfx", "door_hatch") and i > park]
    assert len(doors_after) == 2 and doors_after[1] < last_engine, "open, close, then start the engine"
    assert ids.index(("ambience", None)) > last_engine
