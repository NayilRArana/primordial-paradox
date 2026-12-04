#!/usr/bin/env python3
"""R15 facing audit tests: speakers and listeners face each other while talking.

The audit simulates every scene in data/scenes/all.json against the actor
placements in data/maps/all.json (hero default facing down, spawn facing
down, move and face commands applied in order, dialogue speakers read from
data/dialogue/all.json; the hero speaker is zander). At every say and talk
beat it checks that every placed party faces the other party, using the same
dominant axis rule, ties horizontal, as pp_world_face_toward in
game/scripts/pp_overworld/pp_overworld.gml.

Two layers are pinned here. The shipped data layer: after the R15 data fixes,
the only beat the data alone cannot settle is the dock office talk, where the
npc's facing comes from the map row and the scene shape is pinned by
tests/test_scene_talk.py, so that beat is settled by the scene talk code in
game/scripts/pp_scene/pp_scene.gml instead. The code layer: the overworld
talk branch and both scene beat cases call pp_overworld_face_each_other
before the box opens, and the dialogue branch returns before the free walk,
so nobody turns mid talk.

Run: .venv/Scripts/python.exe -m pytest tests/test_r15_facing.py -q
No em dash or en dash anywhere in this file.
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8-sig") as handle:
        return json.load(handle)


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8-sig") as handle:
        return handle.read()


OVERWORLD = read("game/scripts/pp_overworld/pp_overworld.gml")
SCENE = read("game/scripts/pp_scene/pp_scene.gml")
SCENES = load("data/scenes/all.json")["scenes"]
DIALOGUE = {row["id"]: row for row in load("data/dialogue/all.json")["dialogue"]}
MAPS = {row["id"]: row for row in load("data/maps/all.json")["maps"]}
VEC = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def toward(fx, fy, tx, ty):
    dx, dy = tx - fx, ty - fy
    if dx == 0 and dy == 0:
        return ""
    if abs(dx) >= abs(dy):
        return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


def speakers_of(dialogue_id):
    row = DIALOGUE.get(dialogue_id)
    result = set()
    if row is None:
        return result
    result.add(str(row.get("speaker", "")))
    for page in row.get("pages") or []:
        if isinstance(page, dict):
            result.add(str(page.get("speaker", "")))
    result.discard("")
    return result


def simulate(shipped=False):
    """Walk every scene and return (offenders, checks, skips, checked_ids).

    With shipped=True the say and talk beats first apply what the shipped code
    does at open (pp_overworld_face_each_other), so a beat the code settles
    passes even when the data alone leaves it sideways.
    """
    offenders, checks, skips = [], [], []
    checked = []
    for scene in SCENES:
        checked.append(scene["id"])
        actors = {}
        for actor in (MAPS.get(scene.get("map", ""), {}).get("actors") or []):
            actors[actor["id"]] = {
                "x": actor["x"], "y": actor["y"], "facing": actor.get("facing", "down"),
            }
        start = scene.get("start") or {"x": 0, "y": 0}
        hero = {"x": start["x"], "y": start["y"], "facing": "down"}

        def party(name):
            return hero if name in ("zander", "hero") else actors.get(name)

        def face_each_other(a, b):
            a["facing"] = toward(a["x"], a["y"], b["x"], b["y"]) or a["facing"]
            b["facing"] = toward(b["x"], b["y"], a["x"], a["y"]) or b["facing"]

        def beat(index, kind, dialogue_id=None, npc=None):
            if kind == "talk":
                names = {"zander", npc}
            else:
                spoken = speakers_of(dialogue_id) - {"narrator"}
                if not spoken:
                    return
                names = set(spoken)
                if "zander" not in names:
                    names.add("zander")
            placed = []
            for name in sorted(names):
                found = party(name)
                if found is None:
                    skips.append("%s[%d] %s %s: %s has no placed actor" % (
                        scene["id"], index, kind, dialogue_id or npc, name))
                else:
                    placed.append((name, found))
            if len(placed) < 2:
                return
            if shipped:
                face_each_other(hero, placed[0][1] if placed[0][0] != "zander" else placed[1][1])
                for name, found in placed:
                    if name != "zander":
                        face_each_other(hero, found)
            for name, found in placed:
                other_name, other = next(item for item in placed if item[0] != name)
                want = toward(found["x"], found["y"], other["x"], other["y"])
                checks.append("%s[%d] %s %s: %s faces %s, wants %s toward %s" % (
                    scene["id"], index, kind, dialogue_id or npc, name, found["facing"], want, other_name))
                if found["facing"] != want:
                    offenders.append("%s[%d] %s %s: %s faces %s, wants %s toward %s" % (
                        scene["id"], index, kind, dialogue_id or npc, name, found["facing"], want, other_name))

        for index, cmd in enumerate(scene.get("commands") or []):
            kind = cmd.get("cmd")
            if kind == "spawn":
                actors[cmd["actor"]] = {"x": cmd["x"], "y": cmd["y"], "facing": "down"}
            elif kind == "destroy":
                actors.pop(cmd.get("actor"), None)
            elif kind == "face":
                found = party(cmd.get("actor", "hero"))
                if found is not None:
                    found["facing"] = cmd.get("dir", "down")
            elif kind == "move":
                found = party(cmd.get("actor", "hero"))
                if found is not None:
                    vx, vy = VEC.get(cmd.get("dir", "down"), (0, 0))
                    tiles = cmd.get("tiles", 1)
                    found["x"] += vx * tiles
                    found["y"] += vy * tiles
                    found["facing"] = cmd.get("dir", "down")
            elif kind == "say":
                beat(index, "say", dialogue_id=cmd.get("id"))
            elif kind == "talk":
                beat(index, "talk", npc=cmd.get("npc"))
    return offenders, checks, skips, checked


def function_body(text, name):
    start = text.find("function " + name + "(")
    assert start >= 0, name
    nxt = text.find("\nfunction ", start + 1)
    return text[start:] if nxt < 0 else text[start:nxt]


# ---------------------------------------------------------------------------------------------------------------
# The audit itself over the shipped data.


def test_audit_covers_every_scene():
    offenders, checks, skips, checked = simulate()
    assert checked == [scene["id"] for scene in SCENES]
    assert len(checked) == len(SCENES) >= 27
    assert checks, "no two actor beats were checked at all"


def test_every_say_dialogue_id_resolves():
    for scene in SCENES:
        for cmd in scene.get("commands") or []:
            if cmd.get("cmd") == "say":
                assert cmd["id"] in DIALOGUE, "%s says missing dialogue %r" % (scene["id"], cmd["id"])


def test_every_talk_npc_is_a_map_actor():
    for scene in SCENES:
        actors = {actor["id"] for actor in (MAPS.get(scene.get("map", ""), {}).get("actors") or [])}
        spawned = {cmd["actor"] for cmd in scene.get("commands") or [] if cmd.get("cmd") == "spawn"}
        for cmd in scene.get("commands") or []:
            if cmd.get("cmd") == "talk":
                assert cmd["npc"] in actors or cmd["npc"] in spawned, (
                    "%s talks to %r who is on neither the map nor spawned" % (scene["id"], cmd["npc"]))


def test_data_alone_leaves_only_the_code_settled_talk():
    offenders, checks, skips, checked = simulate(shipped=False)
    talk_only = [item for item in offenders if " talk " in item]
    assert offenders == talk_only, "say beats still sideways in the data: %r" % (offenders,)
    assert len(offenders) == 1, offenders
    assert offenders[0].startswith("quay_dock_office_play"), offenders
    assert "nye" in offenders[0], offenders


def test_shipped_audit_has_zero_offenders():
    offenders, checks, skips, checked = simulate(shipped=True)
    assert offenders == [], offenders


def test_face_rule_is_dominant_axis_with_horizontal_ties():
    assert toward(6, 9, 8, 7) == "right"
    assert toward(8, 7, 6, 9) == "left"
    assert toward(23, 30, 23, 31) == "down"
    assert toward(23, 31, 23, 30) == "up"
    assert toward(15, 14, 14, 14) == "left"
    assert toward(15, 10, 16, 6) == "up"
    assert toward(5, 5, 5, 5) == ""


# ---------------------------------------------------------------------------------------------------------------
# The data fixes the audit found.


def face_commands(scene_id):
    scene = next(row for row in SCENES if row["id"] == scene_id)
    return [(cmd.get("actor", "hero"), cmd.get("dir")) for cmd in scene["commands"] if cmd.get("cmd") == "face"]


def test_morgan_encounter_faces_each_other_in_the_data():
    assert face_commands("quay_morgan_encounter") == [("hero", "down"), ("morgan", "up")]


def test_morgan_spare_faces_each_other_in_the_data():
    assert face_commands("quay_morgan_spare") == [("hero", "down"), ("morgan", "up")]


def test_dock_office_hero_faces_the_counter_in_the_data():
    assert ("hero", "right") in face_commands("quay_dock_office_play")


def test_carpark_faces_each_other_in_the_data():
    faces = face_commands("s0_carpark")
    assert ("hero", "left") in faces and ("konrad", "right") in faces
    assert ("hero", "up") in faces


def test_quay_intro_faces_each_other_in_the_data():
    faces = face_commands("s0_quay")
    assert ("hero", "left") in faces and ("konrad", "right") in faces


def test_map_actor_dialogues_resolve_for_the_overworld_talk():
    for row in MAPS.values():
        for actor in row.get("actors") or []:
            if actor.get("dialogue"):
                assert actor["dialogue"] in DIALOGUE, (
                    "map actor %r opens missing dialogue %r" % (actor["id"], actor["dialogue"]))


# ---------------------------------------------------------------------------------------------------------------
# The code layer that settles every talk, including the dock office one.


def test_face_toward_helper_uses_the_dominant_axis():
    body = function_body(OVERWORLD, "pp_world_face_toward")
    assert "abs(_dx) >= abs(_dy)" in body
    assert '(_dx > 0) ? "right" : "left"' in body
    assert '(_dy > 0) ? "down" : "up"' in body


def test_face_each_other_sets_both_facings():
    body = function_body(OVERWORLD, "pp_overworld_face_each_other")
    assert "_hero.facing = _hero_face" in body
    assert "_actor.facing = _actor_face" in body
    assert "pp_world_face_toward(_hero.tx, _hero.ty, _actor.tx, _actor.ty)" in body
    assert "pp_world_face_toward(_actor.tx, _actor.ty, _hero.tx, _hero.ty)" in body


def test_overworld_talk_start_faces_both_before_any_outcome():
    step = function_body(OVERWORLD, "pp_overworld_step")
    branch = step[step.index("pp_overworld_actor_ahead(_world)"):]
    branch = branch[:branch.index("var _target = pp_overworld_confirm_target")]
    call = branch.index("pp_overworld_face_each_other(_world.hero, _talk)")
    assert call < branch.index("_world.dialogue = pp_flow_actor_talk"), (
        "the overworld talk faces the pair only after the box already opened")
    assert call < branch.index("pp_shop_open"), "the shop outcome opens before the pair faces each other"
    assert call < branch.index("pp_flow_actor_scene_start"), "the scene outcome opens before the pair faces each other"
    assert call < branch.index("pp_overworld_fight_ask"), "the fight ask opens before the pair faces each other"


def test_scene_say_beat_faces_placed_speakers():
    body = function_body(SCENE, "pp_scene_command_start")
    say = body[body.index('case "say":'):body.index('case "move":')]
    assert "pp_overworld_face_each_other(_world.hero, _spk_actor)" in say


def test_scene_talk_beat_faces_the_npc():
    body = function_body(SCENE, "pp_scene_command_start")
    talk = body[body.index('case "talk":'):body.index('case "setflag":')]
    assert "pp_overworld_face_each_other(_world.hero, _talk_actor)" in talk


def test_nobody_turns_mid_talk_in_the_overworld():
    step = function_body(OVERWORLD, "pp_overworld_step")
    dialogue = step.index("if (!pp_dialogue_closed(_world.dialogue))")
    walk = step.index("pp_world_free_step(_world)")
    assert dialogue < walk, "the walk now runs while a dialogue box is open"
    between = step[dialogue:walk]
    assert "pp_world_free_step" not in between
    assert "pp_world_face_input" not in between
    scene = function_body(SCENE, "pp_scene_step")
    dialogue_state = scene[scene.index('case "dialogue":'):scene.index('case "move":')]
    assert "pp_scene_actors_walk" not in dialogue_state
    assert "pp_world_move_step" not in dialogue_state
