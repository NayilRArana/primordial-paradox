"""tests/test_car_park.py: the intro's car park, and the route that plays it (card PP-CUTSCENE-REAL, t_83c3840b).

The card asks for four things this file can prove from the data alone:

1. a car park beside the halls that reads as one, drawn at the shipped scale in the shipped style, with no new art and
   a palette set measured from its own cells rather than borrowed,
2. a cold boot to control with no input, which is the intro playing to its end on its own holds,
3. the intro's beats in the card's order, with a cut to black that reaches black and a merge that is not silent,
4. the quay arriving after the car park, and control handed to the player there.

What it cannot prove is what the screen looks like at 60 Hz; that is the capture's job, and it is recorded in
knowledge/INTRO-CAPTURE-2026-11-20.md when there is one. Nothing here guesses at a picture.

The map is generated, so the row is checked by regenerating it: `tools/make_car_park.py --check` is the same
comparison this file runs in memory, and a row edited by hand fails both.
"""

import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOLS = os.path.join(ROOT, "tools")
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import make_car_park as park  # noqa: E402
import make_wessex_court as court  # noqa: E402

QUAY = "southampton_town_quay"


def read_json(rel):
    with io.open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def read_text(rel):
    with io.open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as handle:
        return handle.read()


def maps():
    return {row["id"]: row for row in read_json("data/maps/all.json")["maps"]}


def scenes():
    return {row["id"]: row for row in read_json("data/scenes/all.json")["scenes"]}


def route():
    return read_json("data/slice.json")["route"]


# ---------------------------------------------------------------------------------------------------------------
# 1: the room is the sheet's own, and it is where the scene says it is.

def test_the_car_park_row_exists_and_is_the_room_size():
    row = maps().get(park.MAP_ID)
    assert row is not None, "data/maps/all.json carries no %r row" % park.MAP_ID
    assert row["width"] == court.W and row["height"] == court.H, \
        "the car park is %dx%d, the room scale is %dx%d" % (row["width"], row["height"], court.W, court.H)
    assert len(row["tiles"]) == court.H and len(row["collision"]) == court.H
    for line in row["tiles"]:
        assert len(line) == court.W, "a tile row is %d wide" % len(line)
    for line in row["collision"]:
        assert len(line) == court.W
        assert set(line) <= {"0", "1"}, "collision holds something other than 0 and 1"


def test_the_car_park_spends_no_art_the_sheet_does_not_carry():
    """Every cell is a tile of the shipped sheet, proved by regenerating the row from the layout."""
    layout = park.load_layout()
    index, by_glyph = park.sheet_index()
    grid, _collision, _missing = park.paint(layout, index, by_glyph)
    row = maps()[park.MAP_ID]
    assert row["tiles"] == grid, "the committed tile rows are not what the sheet draws from the layout"
    chars = set("".join(grid))
    assert chars <= set(row["tile_legend"]), "a character is drawn that the legend does not name"
    assert row["tile_legend"] == maps()[court.MAP_ID]["tile_legend"], \
        "the car park carries a legend of its own; one sheet means one legend"


def test_the_car_park_has_its_own_set_inside_the_cap():
    """Card t_16be17dc: the room names a set of its own, that set answers every role the room draws, and it fits.

    The courtyard's set is spent on the courtyard's sheet colours, so `text` and `dim` cannot both ride on it. This
    room's set is measured from this room's own cells: every role the cells paint, plus the two roles a set has to
    answer without drawing them. The picture is still the courtyard's, so no new art, but the colours are this room's.
    """
    row = maps()[park.MAP_ID]
    yard = maps()[court.MAP_ID]
    assert row["tileset"] == yard["tileset"], "the car park draws from a different sheet"
    assert row["tile_legend"] == yard["tile_legend"], "one sheet means one legend"

    sets = {entry["id"]: entry for entry in read_json("data/room_palettes.json")["sets"]}
    assert row["room_palette"] == park.ROOM_PALETTE, \
        "the car park names %r, and its own set is %r" % (row["room_palette"], park.ROOM_PALETTE)
    assert row["room_palette"] in sets, "the car park names a set the palette file does not carry"
    roles = sets[row["room_palette"]]["roles"]
    assert len(roles) <= 16, "the car park's set declares %d roles, the cap is 16" % len(roles)
    for role in ("text", "dim"):
        assert role in roles, "the car park's set does not declare %r, so the room draws it as PP_COLOUR_MISSING" % role

    # Every role the room's own cells paint is in the set, and every sheet role the set names is a role it paints.
    spent = park.roles_spent(park.load_layout())
    assert spent <= set(roles), "the room paints %s, which its set does not declare" % sorted(spent - set(roles))
    assert set(roles) - spent == {"text", "dim"}, \
        "the set claims %s, which the room's cells never paint" % sorted(set(roles) - spent - {"text", "dim"})
    assert row["palette_indices"] == sorted({court.ROLE[role] for role in roles if role in court.ROLE}), \
        "the row's palette_indices are not what its own set resolves to"
    assert row["music"] == park.MUSIC


def test_the_car_park_generator_is_current():
    """The committed row and set are exactly what the tool writes, which is what --check compares in the build's words."""
    layout = park.load_layout()
    index, by_glyph = park.sheet_index()
    grid, collision, _missing = park.paint(layout, index, by_glyph)
    spent = park.roles_spent(layout)
    room = park.map_row(grid, collision, spent)
    rebuilt = json.loads(court.splice_room(read_text("data/maps/all.json"), park.MAP_ID, room))
    assert rebuilt == read_json("data/maps/all.json"), \
        "data/maps/all.json is stale against tools/make_car_park.py; run it"

    entry = park.palette_entry(spent)
    rebuilt_palette = json.loads(court.splice_sets(read_text("data/room_palettes.json"), [entry]))
    assert rebuilt_palette == read_json("data/room_palettes.json"), \
        "data/room_palettes.json is stale against tools/make_car_park.py; run it"


def test_the_car_park_set_resolves_the_wessex_tile_table():
    """The room palette id is what `pp_map_tile_set_for_room` keys on when a row names no sheet, so a set of its own
    needs its own branch: without one, a row that names only the palette would draw the ship's tiles."""
    text = read_text("game/scripts/pp_map_tile/pp_map_tile.gml")
    start = text.index("function pp_map_tile_set_for_room")
    body = text[start:text.index("\n}", start)]
    assert 'if (_id == "%s") return PP_TILE_SET_WESSEX_COURT;' % park.ROOM_PALETTE in body, \
        "the car park's set has no tile table branch, so a row without a tileset field would draw the ship's tiles"
    # The room's own row names the sheet, so the branch is a fallback and not the path this row takes.
    assert maps()[park.MAP_ID]["tileset"] == court.SHEET_NAME


def test_the_bays_and_the_lane_are_walkable_and_the_walls_are_not():
    row = maps()[park.MAP_ID]
    for name, spawn in row["spawns"].items():
        x, y = spawn["x"], spawn["y"]
        assert row["collision"][y][x] == "0", "spawn %r stands in a wall at %d,%d" % (name, x, y)
    for x in range(row["width"]):
        assert row["collision"][0][x] == "1", "the north edge is not closed at %d" % x
        assert row["collision"][row["height"] - 1][x] == "1", "the south edge is not closed at %d" % x
    assert park.SPAWN_START != park.SPAWN_DOOR


def test_the_start_can_walk_to_the_reception_door():
    """A flood fill on the row's own collision: the room has one walkable region, joined from the bays to the door."""
    row = maps()[park.MAP_ID]
    start = (park.SPAWN_START["x"], park.SPAWN_START["y"])
    door = (park.SPAWN_DOOR["x"], park.SPAWN_DOOR["y"])
    seen = {start}
    queue = [start]
    while queue:
        x, y = queue.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= ny < len(row["collision"]) and 0 <= nx < len(row["collision"][ny])):
                continue
            if row["collision"][ny][nx] != "0" or (nx, ny) in seen:
                continue
            seen.add((nx, ny))
            queue.append((nx, ny))
    assert door in seen, "the lawn in front of the reception is not reachable from the bays"


# ---------------------------------------------------------------------------------------------------------------
# 2 and 3: the beats, in the card's order, with the two things the card says may not be faked.

def test_both_intro_scenes_exist_and_end_with_end():
    rows = scenes()
    for scene_id in ("s0_carpark", "s0_quay"):
        assert scene_id in rows, "data/scenes/all.json carries no %r" % scene_id
        commands = rows[scene_id]["commands"]
        assert commands[-1]["cmd"] == "end", "%s does not end with end" % scene_id
        assert len(commands) <= 256


def test_the_intro_plays_to_its_end_with_no_input():
    """Every say in the intro carries a hold, and the ones that do not are the failure: a page that waits for a
    key is a page that stops the intro dead with nobody in front of the machine."""
    for scene_id in ("s0_carpark", "s0_quay"):
        for index, cmd in enumerate(scenes()[scene_id]["commands"]):
            if cmd["cmd"] == "say":
                assert cmd.get("hold", 0) >= 60, \
                    "%s[%d] says %r with a hold of %r; the intro may not wait for a key" % (
                        scene_id, index, cmd["id"], cmd.get("hold"))
            if cmd["cmd"] == "wait":
                assert cmd["steps"] <= 600


def test_the_car_park_beats_are_in_the_cards_order():
    """B1 the engine and the walk, B2 a cut to black, B3 the same place again with Urien calling out, B4 the drive
    out. Order, not prose: the card's beat list is the contract."""
    commands = scenes()["s0_carpark"]["commands"]
    kinds = [c["cmd"] for c in commands]
    assert kinds[0] == "fade" and commands[0]["mode"] == "in"
    first_bed = next(i for i, c in enumerate(commands) if c["cmd"] == "ambience")
    assert commands[first_bed]["id"] == "car_engine_loop", "B1 opens on a car that is not audible"
    spawn_at = next(i for i, c in enumerate(commands) if c["cmd"] == "spawn" and c["actor"] == "konrad")
    first_move = next(i for i, c in enumerate(commands) if c["cmd"] == "move")
    assert first_bed < spawn_at < first_move, "B1: the engine, then the pair, then the walk"

    cuts = [i for i, c in enumerate(commands) if c["cmd"] == "fade" and c["mode"] == "out"]
    assert cuts, "B2 has no cut to black"
    cut = cuts[0]
    assert commands[cut]["steps"] == 1, "B2's cut takes %r steps; the card asks for a cut, not a dip" % commands[cut]["steps"]
    hold = commands[cut + 1]
    assert hold["cmd"] == "wait" and hold["steps"] >= 60, "B2's black is not held"
    # 2026-11-29: Urien is spawned during the black (a spawn is not a beat), so the cut back in is the next fade.
    after = [c for c in commands[cut + 2:cut + 4] if c["cmd"] != "spawn"]
    assert any(c["cmd"] == "spawn" and c["actor"] == "urien" for c in commands[cut + 2:cut + 4]),         "Urien is not on the floor when B3 cuts back in"
    back_in = after[0]
    assert back_in["cmd"] == "fade" and back_in["mode"] == "in" and back_in["steps"] == 1, \
        "B3 does not cut back in"

    urien = [c for c in commands[cut + 3:] if c["cmd"] == "say"]
    assert urien, "B3 has no one calling out"
    plea = [c for c in urien if c["id"].startswith("c_urien")]
    assert len(plea) >= 2, "Urien calls out once and never pleads"

    last_move = max(i for i, c in enumerate(commands) if c["cmd"] == "move")
    tail = [c["cmd"] for c in commands[last_move:]]
    assert "fade" in tail, "B4 has no cut away from the room"
    assert commands[-2]["cmd"] == "ambience" and commands[-2].get("stop") is True, \
        "the car park's bed is never stopped"


def test_the_quay_beat_is_a_cut_and_the_merge_is_not_silent():
    """B6 the storm, B7 Konrad's sprite walking into Zander's and being destroyed, and nothing silent about it."""
    commands = scenes()["s0_quay"]["commands"]
    assert commands[0]["cmd"] == "fade" and commands[0]["mode"] == "in"
    beds = [c for c in commands if c["cmd"] == "ambience" and c.get("id")]
    assert beds and beds[0]["id"] == "water_quay", "B6 asks for wind and water; the water is not held"
    storm = [c["cmd"] for c in commands]
    assert "flash" in storm and "shake" in storm, "B6's storm never touches the frame"

    spawn = next(i for i, c in enumerate(commands) if c["cmd"] == "spawn" and c["actor"] == "konrad")
    walk = [i for i, c in enumerate(commands) if c["cmd"] == "move" and c.get("actor") == "konrad"]
    assert walk, "B7 has no sprite walking"
    merge = next(i for i, c in enumerate(commands) if c["cmd"] == "sfx" and c["id"] == "merge_swell")
    gone = next(i for i, c in enumerate(commands) if c["cmd"] == "destroy" and c["actor"] == "konrad")
    assert spawn < walk[0] < merge < gone, "B7: Konrad spawned, walked, then the sound, then destroyed"
    assert commands[walk[0]]["tiles"] == 1, "Konrad walks %r tiles; the card says into Zander's sprite" % commands[walk[0]]["tiles"]


def test_the_merge_sound_is_a_looping_effects_own_opposite():
    """merge_swell is a one shot, so it is fired by sfx and never held by ambience; the two beds are loops and are
    never fired as one shots."""
    sounds = {row["id"]: row for row in read_json("data/audio.json")["sounds"]}
    assert sounds.get("merge_swell"), "merge_swell is not registered in data/audio.json"
    assert sounds["merge_swell"]["loop"] is False
    for bed in ("park_ambient", "water_quay", "car_engine_loop"):
        assert sounds[bed]["loop"] is True, "%r is held as a bed but registered as a one shot" % bed
        assert os.path.isfile(os.path.join(ROOT, sounds[bed]["delivered_file"])), \
            "%r's file is not in the build" % bed
    for scene_id in ("s0_carpark", "s0_quay"):
        for cmd in scenes()[scene_id]["commands"]:
            if cmd["cmd"] == "ambience" and cmd.get("id"):
                assert sounds[cmd["id"]]["loop"] is True, "%s holds %r as a bed" % (scene_id, cmd["id"])
            if cmd["cmd"] == "sfx":
                assert sounds[cmd["id"]]["loop"] is False, \
                    "%s fires the looping effect %r as a one shot" % (scene_id, cmd["id"])


# ---------------------------------------------------------------------------------------------------------------
# 4: the route: the crawl hands to the car park, the car park to the quay's arrival, and the arrival to the map.

def test_the_route_runs_from_the_crawl_to_the_quay_through_the_intro():
    steps = {step["id"]: step for step in route()["steps"]}
    for step_id in ("carpark", "arrive", "quay"):
        assert step_id in steps, "the route has no %r step" % step_id
    assert steps["crawl"]["next"] == "carpark", \
        "the crawl hands to %r; the intro is not in the route" % steps["crawl"]["next"]
    assert steps["carpark"]["kind"] == "scene" and steps["carpark"]["scene"] == "s0_carpark"
    assert steps["carpark"]["next"] == "arrive"
    assert steps["arrive"]["kind"] == "scene" and steps["arrive"]["scene"] == "s0_quay"
    assert steps["arrive"]["next"] == "quay"
    assert steps["quay"]["kind"] == "map" and steps["quay"]["map"] == QUAY
    assert steps["quay"]["spawn"] == "start", "the quay hands control on a spawn that is not start"
    first = route()["first"]
    seen, here = [], first
    while here:
        assert here not in seen, "the route loops at %r" % here
        assert here in steps, "the route names %r, which it does not carry" % here
        seen.append(here)
        here = steps[here].get("next", "")
    for step_id in ("carpark", "arrive", "quay"):
        assert step_id in seen, "step %r is unreachable from %r" % (step_id, first)


def test_the_quay_arrival_scene_starts_where_the_route_spawn_is():
    """Control is handed to the player on the tile the route's own spawn names, so the merge cannot leave them
    anywhere a trigger or a wall would greet them."""
    scene = scenes()["s0_quay"]
    assert scene["map"] == QUAY
    spawn = maps()[QUAY]["spawns"]["start"]
    assert (scene["start"]["x"], scene["start"]["y"]) == (spawn["x"], spawn["y"]), \
        "the arrival scene starts at %r, the route's spawn is %r" % (scene["start"], spawn)
    row = maps()[QUAY]
    assert row["collision"][spawn["y"]][spawn["x"]] == "0"


def test_the_car_park_scene_starts_on_its_own_spawn():
    scene = scenes()["s0_carpark"]
    assert scene["map"] == park.MAP_ID
    assert (scene["start"]["x"], scene["start"]["y"]) == (park.SPAWN_START["x"], park.SPAWN_START["y"])
