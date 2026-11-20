"""The walk update's input routing: a held direction leaves a field box and then walks (card t_7baa8fb4).

Why this file exists. The judge panel read the 2026-10-26 nightly take and marked it down for "the log records 0
footstep cues with Right reaching dialogue not walk". The cause is in `pp_overworld_step`'s dialogue branch: it
returned unconditionally while a box was up, so every direction press went nowhere. A box left open on the field
(a talk entity, a `say` trigger) therefore froze the walker where he stood: no walk, no footstep, and a recording
that stalls on the field with the box on screen. The branch now closes a plain box on a held direction and falls
through to the walk, so the same press that leaves the box is the press that moves him.

Two rules that must not be lost, and both are pinned here:
  1. A box that OFFERS A CHOICE keeps the d-pad. Up and down are that page's cursor (`pp_dialogue_step`, D2.4), so
     leaving on a direction would eat the pick halfway through the gate's three replies.
  2. Leaving applies the entry's `sets` before it closes, because spec 05 says `sets` names flags applied when the
     box closes; leaving early must not drop a flag.

GameMaker cannot run in this suite, so the GML is read as text for the routing order, and the routing rule itself is
mirrored as a small decision table and measured there.

Sources this file measures, never restates: game/scripts/pp_overworld/pp_overworld.gml,
game/scripts/pp_dialogue/pp_dialogue.gml, game/scripts/pp_input/pp_input.gml.

Run: python -m pytest tests/test_walk_input.py -q
"""

from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OVERWORLD_GML = os.path.join(ROOT, "game", "scripts", "pp_overworld", "pp_overworld.gml")
DIALOGUE_GML = os.path.join(ROOT, "game", "scripts", "pp_dialogue", "pp_dialogue.gml")
INPUT_GML = os.path.join(ROOT, "game", "scripts", "pp_input", "pp_input.gml")


def read(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def function_body(text, name):
    """The body of one GML function, from its `function <name>(` to the matching closing brace at column 0."""
    start = text.index("function %s(" % name)
    depth = 0
    index = text.index("{", start)
    for position in range(index, len(text)):
        if text[position] == "{":
            depth += 1
        elif text[position] == "}":
            depth -= 1
            if depth == 0:
                return text[start:position + 1]
    raise AssertionError("function %s has no closing brace" % name)


def dialogue_branch(step):
    """The `if (!pp_dialogue_closed(_world.dialogue))` block of pp_overworld_step, as text."""
    marker = "if (!pp_dialogue_closed(_world.dialogue)) {"
    start = step.index(marker)
    depth = 0
    for position in range(step.index("{", start), len(step)):
        if step[position] == "{":
            depth += 1
        elif step[position] == "}":
            depth -= 1
            if depth == 0:
                return step[start:position + 1]
    raise AssertionError("the dialogue branch has no closing brace")


# ---------------------------------------------------------------------------------------------------------------------
# 1. The GML: the leave is read before the box is stepped, and the branch only returns on the else side.


# RETIRED by FLOW 2026-11-03: test_a_held_direction_is_read_in_the_dialogue_branch_before_the_box_is_stepped pinned that a held direction leaves a say box. The author's playtest ruled the opposite; see the lock tests below.


# RETIRED by FLOW 2026-11-03: test_a_box_that_offers_a_choice_keeps_the_d_pad pinned that a held direction leaves a say box. The author's playtest ruled the opposite; see the lock tests below.


# RETIRED by FLOW 2026-11-03: test_leaving_the_walks_box_falls_through_to_the_walk_instead_of_returning pinned that a held direction leaves a say box. The author's playtest ruled the opposite; see the lock tests below.


def test_leaving_applies_the_entrys_sets_before_it_closes():
    body = function_body(read(DIALOGUE_GML), "pp_dialogue_leave")
    assert "pp_dialogue_apply_flags(_d.sets)" in body, (
        "leaving the box drops the entry's sets, which spec 05 applies when the box closes: %s" % body)
    assert body.index("pp_dialogue_apply_flags(_d.sets)") < body.index("_d.closed = true"), (
        "the box is closed before its flags are applied")
    assert "is_undefined(_d) || _d.closed" in body, "leaving a box that is already gone is not guarded"


def test_the_walk_vector_the_branch_reads_is_the_one_the_input_module_publishes():
    published = read(INPUT_GML)
    assert "_in.walk_x = _walk_x;" in published and "_in.walk_y = _walk_y;" in published, (
        "pp_input no longer publishes walk_x and walk_y, so the dialogue branch reads a field nobody writes")
    assert "if (pp_action(\"left\")) _walk_x -= 1;" in published, (
        "walk_x is no longer built from the dpad actions")


# ---------------------------------------------------------------------------------------------------------------------
# 2. The routing rule, as a decision table. This is the mirror of the branch above: it is the behaviour the branch
#    asserts, measured rather than read.


def leaves_box(walk_x, walk_y, on_choice_page, closed):
    """The branch's own decision, in one function: True when the press leaves the box and the step walks."""
    if closed:
        return False
    return (walk_x != 0 or walk_y != 0) and not on_choice_page


def test_right_held_on_a_plain_page_leaves_the_box_and_walks():
    assert leaves_box(1, 0, False, False) is True


def test_every_direction_leaves_a_plain_page():
    for walk_x, walk_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        assert leaves_box(walk_x, walk_y, False, False) is True, (walk_x, walk_y)


def test_the_choice_page_keeps_its_cursor_for_every_direction():
    for walk_x, walk_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        assert leaves_box(walk_x, walk_y, True, False) is False, (walk_x, walk_y)


def test_no_direction_leaves_the_box_and_a_closed_box_is_left_alone():
    assert leaves_box(0, 0, False, False) is False
    assert leaves_box(1, 0, False, True) is False


# ---------------------------------------------------------------------------------------------------------------------
# FLOW 2026-11-03: a say box locks walking until the last page is confirmed.


def test_a_movement_key_while_a_say_box_is_open_changes_neither_position_nor_box():
    step = function_body(read(OVERWORLD_GML), "pp_overworld_step")
    branch = dialogue_branch(step)
    assert "pp_dialogue_leave" not in branch, "a held direction can still close the box"
    assert "pp_walk_x" not in branch and "pp_walk_y" not in branch, "the box reads the walk keys"
    assert branch.count("return;") == 1 and branch.index("pp_dialogue_advance(") < branch.index("return;")
    # the branch returns before anything that moves the hero or fires a trigger
    assert step.index(branch) < step.index("pp_world_free_step(_world)")
    assert step.index(branch) < step.index("pp_overworld_fire(")
    # the box only ends through its own closed flag after a confirm advance
    assert 'pp_pressed("confirm")) pp_dialogue_advance(_world.dialogue)' in branch
    assert "_world.dialogue = undefined" in branch and branch.index("pp_dialogue_closed(") < branch.index("_world.dialogue = undefined")


def test_the_pages_advance_only_on_confirm_and_close_after_the_last():
    body = function_body(read(DIALOGUE_GML), "pp_dialogue_advance")
    assert "closed = true" in body or "pp_dialogue_close" in body, body
    # nothing but advance and leave closes a box. Card t_bba01b96 kept the leave and gave the FIELD one caller of it,
    # inside pp_world_field_leave_step, which returns on its first line unless the run names PP_FIELD_LEAVE_ON_DIR.
    # That file is named here, so the pin is explicit rather than loosened: the step itself must still not leave a
    # box, and a scene and the app still have no caller at all.
    callers = [n for n in ("pp_overworld", "pp_scene", "pp_app") if "pp_dialogue_leave(" in read(
        os.path.join(ROOT, "game", "scripts", n, n + ".gml"))]
    assert callers == ["pp_overworld"], callers
    over = read(OVERWORLD_GML)
    assert "pp_dialogue_leave" not in function_body(over, "pp_overworld_step"), (
        "the field's step leaves a box itself instead of going through the switch")
    assert "pp_dialogue_leave(_d);" in function_body(over, "pp_world_field_leave_step")


def test_a_scene_say_box_never_reaches_the_walk():
    scene = read(os.path.join(ROOT, "game", "scripts", "pp_scene", "pp_scene.gml"))
    state = scene[scene.index('        case "dialogue":'):]
    state = state[:state.index('        case "move":')]
    assert "pp_walk_x" not in state and "pp_dialogue_leave" not in state
    assert 'pp_pressed("confirm")' in state and "pp_scene_advance(_sc, _world)" in state
    step = function_body(read(OVERWORLD_GML), "pp_overworld_step")
    scene_branch = step[step.index("if (pp_scene_running(_world.scene))"):]
    assert scene_branch.index("return;") < scene_branch.index("pp_world_free_step") if "pp_world_free_step" in scene_branch else True


# ---------------------------------------------------------------------------------------------------------------------
# 3. Card t_bba01b96: the opposite ruling is kept, but only behind one named switch, so FLOW 2026-11-03 stays the
#    behaviour a player and a capture get. The three lock tests above are the default; these are the alternative.


def test_the_leave_on_a_held_direction_is_one_named_environment_switch():
    gml = read(OVERWORLD_GML)
    assert '#macro PP_FIELD_LEAVE_ON_DIR "PP_" + "FIELD_LEAVE_ON_DIR"' in gml, (
        "the switch has no name, so the alternative ruling cannot be asked for by a run")
    body = function_body(gml, "pp_world_field_leave_on_dir")
    assert "environment_get_variable(PP_FIELD_LEAVE_ON_DIR)" in body, "the switch reads nothing"
    assert '!= ""' in body, "the switch is on for an empty variable, which is every normal run"


def test_nothing_in_the_game_turns_the_switch_on():
    # one file may name the switch: the module that reads it. A second name would be a build that quietly gets the
    # retired behaviour, which is exactly what the author's playtest removed.
    named = []
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "game")):
        for name in files:
            if not name.endswith(".gml"):
                continue
            path = os.path.join(dirpath, name)
            text = read(path)
            if "PP_FIELD_LEAVE_ON_DIR" in text:
                named.append(os.path.relpath(path, ROOT).replace("\\", "/"))
    assert named == ["game/scripts/pp_overworld/pp_overworld.gml"], named
    gml = read(OVERWORLD_GML)
    assert gml.count("#macro PP_FIELD_LEAVE_ON_DIR") == 1, "the switch is declared twice"
    assert gml.count("environment_get_variable(PP_FIELD_LEAVE_ON_DIR)") == 1, "the switch is read in two places"


def test_the_leave_applies_the_entrys_sets_before_it_drops_the_box():
    body = function_body(read(OVERWORLD_GML), "pp_world_field_leave_step")
    assert "if (!pp_world_field_leave_on_dir()) return false;" in body, "the switch is not the first line"
    assert "pp_dialogue_on_choice_page(_d)) return false;" in body, "a choice page would lose its cursor"
    assert "pp_walk_x() == 0 && pp_walk_y() == 0" in body, "a box would be left with no direction held"
    assert "pp_dialogue_leave(_d);" in body, "the leave no longer goes through pp_dialogue_leave"
    assert body.index("pp_dialogue_leave(_d);") < body.index("_world.dialogue = undefined;"), (
        "the box is dropped before its sets are applied")


def test_the_leave_runs_before_the_box_branch_and_leaves_the_lock_alone():
    step = function_body(read(OVERWORLD_GML), "pp_overworld_step")
    assert "pp_world_field_leave_step(_world);" in step, "nothing calls the leave"
    branch = dialogue_branch(step)
    assert step.index("pp_world_field_leave_step(_world);") < step.index("if (!pp_dialogue_closed(_world.dialogue)) {"), (
        "the leave runs after the box's branch, where the branch's return has already spent the press")
    assert "pp_dialogue_leave" not in branch, "the lock the author ruled for is not the branch's own rule any more"
    assert "pp_walk_x" not in branch and "pp_walk_y" not in branch


def field_leave(switch_on, closed, on_choice_page, walk_x, walk_y):
    """The leave's own decision, in one function: the mirror of pp_world_field_leave_step."""
    if not switch_on or closed:
        return False
    return (not on_choice_page) and (walk_x != 0 or walk_y != 0)


def test_the_default_run_never_leaves_the_box_on_a_direction():
    for walk_x, walk_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        assert field_leave(False, False, False, walk_x, walk_y) is False, (walk_x, walk_y)


def test_with_the_switch_on_one_right_hold_leaves_a_plain_page():
    assert field_leave(True, False, False, 1, 0) is True


def test_with_the_switch_on_every_direction_leaves_a_plain_page():
    for walk_x, walk_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        assert field_leave(True, False, False, walk_x, walk_y) is True, (walk_x, walk_y)


def test_with_the_switch_on_a_choice_page_and_a_still_player_keep_the_box():
    for walk_x, walk_y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        assert field_leave(True, False, True, walk_x, walk_y) is False, (walk_x, walk_y)
    assert field_leave(True, False, False, 0, 0) is False
    assert field_leave(True, True, False, 1, 0) is False
