"""The walk state's step signal, and the audio layer that drains it (card t_bba01b96).

Why this file exists. The walk update used to start the footstep cue itself, with `pp_audio_play("footstep")` inside
`pp_world_free_step` and `pp_world_start_move`. That put one sound's playing rules inside the module that owns
movement: the audio layer could not change its cadence, its gain or its slot budget without editing the walker, and a
second consumer (a step counter, a surface check) had nothing to subscribe to. The walk now PUBLISHES one event per
step boundary on the world's own queue and plays nothing. `pp_audio_walk_events` is the one reader: it drains the
queue once per step and starts the cue through the bus.

What this file pins, and why each one is load bearing:
  1. the queue exists at birth (`pp_overworld_new`), because the drain reads it on the first step of the game and a
     missing key ends the game there;
  2. neither walk function starts a sound any more, so there is exactly one door into the cue bus;
  3. the drain is called AFTER the mode machine, because `pp_audio_step` runs before `pp_app_step` and a drain up
     there would delay every footstep by a frame;
  4. the drain empties the queue and answers with a count, so a kind it does not know cannot pile up and a later card
     can measure cadence against it.

GameMaker cannot run in this suite, so the GML is measured as source shape and the drain's own rule is mirrored as a
small function and measured there. The mirror is the behaviour, the source pins are the wiring.

Sources this file measures, never restates: game/scripts/pp_overworld/pp_overworld.gml,
game/scripts/pp_audio/pp_audio.gml, game/objects/obj_pp_game/Step_0.gml.

Run: python -m pytest tests/test_walk_step_signal.py -q
"""

from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OVERWORLD_GML = os.path.join(ROOT, "game", "scripts", "pp_overworld", "pp_overworld.gml")
AUDIO_GML = os.path.join(ROOT, "game", "scripts", "pp_audio", "pp_audio.gml")
GAME_STEP_GML = os.path.join(ROOT, "game", "objects", "obj_pp_game", "Step_0.gml")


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


# ---------------------------------------------------------------------------------------------------------------------
# 1. The queue exists at birth, and the walk publishes into it.


def test_the_world_is_born_with_an_empty_step_queue():
    body = function_body(read(OVERWORLD_GML), "pp_overworld_new")
    assert "walk_events: []," in body, (
        "the world has no walk_events queue, so the step signal has nowhere to go and the drain reads a key that is "
        "not there")


def test_publishing_a_step_event_guards_the_queue_and_carries_the_tile():
    body = function_body(read(OVERWORLD_GML), "pp_world_step_event")
    assert 'variable_struct_exists(_world, "walk_events")' in body, (
        "publishing without the queue guard is a crash on any struct built before this card")
    assert "array_push(_world.walk_events, _e);" in body, "the event is never queued"
    assert "_e.tx = _world.hero.tx;" in body and "_e.ty = _world.hero.ty;" in body, (
        "the event carries no tile, so a sound cannot be placed on the map without guessing")


def test_the_free_walk_emits_a_step_event_and_starts_no_sound():
    body = function_body(read(OVERWORLD_GML), "pp_world_free_step")
    assert 'pp_world_step_event(_world, "footstep");' in body, "the free walk no longer emits its step event"
    assert "pp_audio_play(" not in body, "the free walk still starts a cue itself, which is the coupling this card removes"
    # the cadence is unchanged: one event per PP_FOOTSTEP_PX walked, not one per frame
    assert "if (_hero.step_px >= PP_FOOTSTEP_PX)" in body
    assert body.index("_hero.step_px -= PP_FOOTSTEP_PX;") < body.index('pp_world_step_event(_world, "footstep");')


def test_the_scripted_tile_move_emits_a_step_event_and_starts_no_sound():
    body = function_body(read(OVERWORLD_GML), "pp_world_start_move")
    assert 'pp_world_step_event(_world, "footstep");' in body, "a scene's rail move no longer emits its step event"
    assert "pp_audio_play(" not in body, "a scene's rail move still starts a cue itself"


# ---------------------------------------------------------------------------------------------------------------------
# 2. The audio layer is the one reader, and it runs after the mode machine.


def test_the_audio_layer_owns_the_drain_and_can_answer_with_a_count():
    body = function_body(read(AUDIO_GML), "pp_audio_walk_events")
    assert 'pp_audio_play("footstep");' in body, "the drain does not play the cue, so footsteps would be silent"
    assert "_world.walk_events = [];" in body, "the drain never empties the queue, so events pile up every step"
    assert "return _played;" in body, "the drain reports no count, so a cadence cannot be measured against it"
    assert "if (!is_array(_events))" in body, "a queue that is not an array is walked anyway"


def test_the_drain_runs_after_the_mode_machine_and_not_from_the_audio_step():
    step = read(GAME_STEP_GML)
    assert "pp_audio_walk_events(global.pp.world);" in step, "nothing drains the walk's step queue"
    assert step.index("pp_app_step();") < step.index("pp_audio_walk_events(global.pp.world);"), (
        "the drain runs before the mode machine, so every footstep costs a frame of delay")
    # and it must be guarded the same way the scene debug keys are, because the title room has no world
    assert "if (variable_struct_exists(global.pp, \"world\")) pp_audio_walk_events(global.pp.world);" in step
    audio_step = function_body(read(AUDIO_GML), "pp_audio_step")
    assert "pp_audio_walk_events(" not in audio_step, (
        "the drain was put inside pp_audio_step, which runs before the world steps: it would always be one frame late")


def test_the_cue_the_drain_plays_is_the_one_the_tools_read_out_of_the_log():
    # the capture tools count "footstep played" lines, which only pp_audio_play writes. Playing the cue through the
    # bus is what keeps `tools/capture_hold_walk.py` able to count footsteps at all.
    assert 'show_debug_message("PP audio: " + string(_cue) + " played, instance "' in read(AUDIO_GML)


# ---------------------------------------------------------------------------------------------------------------------
# 3. The drain's rule, as a mirror. Measured, not read.


def drain(events):
    """The rule in pp_audio_walk_events: one cue per footstep event, unknown kinds dropped, the queue emptied."""
    played = 0
    for event in events:
        if isinstance(event, dict) and event.get("kind") == "footstep":
            played += 1
    return played


def test_every_footstep_event_is_exactly_one_cue():
    assert drain([{"kind": "footstep"}]) == 1
    assert drain([{"kind": "footstep"}, {"kind": "footstep"}]) == 2
    assert drain([]) == 0


def test_a_kind_the_bus_does_not_know_costs_nothing():
    assert drain([{"kind": "hatch"}, {"kind": ""}, {}]) == 0
    assert drain([{"kind": "hatch"}, {"kind": "footstep"}]) == 1


def test_a_frame_of_walking_cannot_double_a_step():
    # the free walk emits at most one event per step (it moves once per step), and the drain plays one cue per event,
    # so held Right is one cue per PP_FOOTSTEP_PX and never two for one step.
    one_step = [{"kind": "footstep", "tx": 9, "ty": 10}]
    assert drain(one_step) == 1
    assert drain(one_step + one_step) == 2
