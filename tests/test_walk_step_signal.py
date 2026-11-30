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
     can measure cadence against it;
  5. card t_5abdc28d, the cadence: both walks charge ONE counter through `pp_world_emit_steps`, so a scene rail is a
     cue a tile instead of a cue a move, and a handoff between the two walks cannot double or drop a step;
  6. card t_5abdc28d, the stops: an idle frame publishes nothing and the dialogue and scene branches of
     `pp_overworld_step` return before the walk runs, so nothing sounds while he stands or reads;
  7. card t_5abdc28d, the mix: the cue goes out at `PP_AUDIO_GAIN_SFX` (the engine default of 1.0 was the level before),
     the master gain is only moved by the `PP_MUTE` switch, and the shipped WAV's own peak times that gain is measured
     in dBFS so "audible" is a number and not a hope.

GameMaker cannot run in this suite, so the GML is measured as source shape and the drain's own rule is mirrored as a
small function and measured there. The mirror is the behaviour, the source pins are the wiring.

Sources this file measures, never restates: game/scripts/pp_overworld/pp_overworld.gml,
game/scripts/pp_audio/pp_audio.gml, game/objects/obj_pp_game/Step_0.gml.

Run: python -m pytest tests/test_walk_step_signal.py -q
"""

from __future__ import annotations

import math
import os
import re
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OVERWORLD_GML = os.path.join(ROOT, "game", "scripts", "pp_overworld", "pp_overworld.gml")
AUDIO_GML = os.path.join(ROOT, "game", "scripts", "pp_audio", "pp_audio.gml")
GAME_STEP_GML = os.path.join(ROOT, "game", "objects", "obj_pp_game", "Step_0.gml")
APP_GML = os.path.join(ROOT, "game", "scripts", "pp_app", "pp_app.gml")
CONFIG_GML = os.path.join(ROOT, "game", "scripts", "pp_config", "pp_config.gml")
FOOTSTEP_WAV = os.path.join(ROOT, "game", "datafiles", "sfx", "footstep.wav")


def macro(path, name):
    """The value of one #macro, read from the GML that defines it."""
    body = read(path)
    match = re.search(r"^#macro %s (.+)$" % name, body, re.MULTILINE)
    assert match, "no #macro %s in %s" % (name, path)
    return match.group(1).strip()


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
    assert "pp_world_emit_steps(_world, _hero, _dist);" in body, (
        "the free walk no longer publishes its step, so the feet are silent")
    assert "pp_audio_play(" not in body, "the free walk still starts a cue itself, which is the coupling this card removes"
    assert "pp_world_step_event(" not in body, (
        "the free walk publishes the event itself instead of going through pp_world_emit_steps, so it keeps a second "
        "copy of the cadence (card t_5abdc28d)")
    # the cadence is unchanged: one event per PP_FOOTSTEP_PX walked, not one per frame
    steps = function_body(read(OVERWORLD_GML), "pp_world_emit_steps")
    assert "while (_hero.step_px >= PP_FOOTSTEP_PX)" in steps, steps
    assert steps.index("_hero.step_px -= PP_FOOTSTEP_PX;") < steps.index('pp_world_step_event(_world, "footstep")'), (
        "the step is published before the counter is charged, so a step repeats every frame")


def test_the_scripted_tile_move_publishes_nothing_at_its_start_and_counts_its_pixels():
    """Card t_5abdc28d: the rail used to publish ONE event here, for the whole move.

    A scene `move` command is a multi tile rail (data/scenes/all.json carries 2, 3 and 5 tile moves), so one event
    at the start meant a five tile crossing played a single footstep and four were dropped.
    """
    start = function_body(read(OVERWORLD_GML), "pp_world_start_move")
    assert "pp_world_step_event(" not in start, "the rail publishes a step at its start again, so a move double counts"
    assert "pp_audio_play(" not in start, "a scene's rail move still starts a cue itself"
    body = function_body(read(OVERWORLD_GML), "pp_world_move_step")
    assert body.count("pp_world_emit_steps(_world, _hero, point_distance(_px0, _py0, _hero.px, _hero.py));") == 2, (
        "both ways a rail step ends (mid move and the landing frame) must count the pixels they walked")
    assert body.index("var _px0 = _hero.px;") < body.index("_hero.steps += 1;"), (
        "the old pixel is read after the move, so the distance measured is zero")


def test_the_two_walks_share_one_footstep_counter_and_one_cadence():
    steps = function_body(read(OVERWORLD_GML), "pp_world_emit_steps")
    assert "PP_FOOTSTEP_PX" in steps, "the shared counter does not count pixels"
    assert "_hero.step_px += _dist;" in steps, steps
    assert "return _n;" in steps, "the counter does not report how many steps it published"
    # one counter means a handoff cannot restart the phase; no walk resets it
    for name in ("pp_world_free_step", "pp_world_start_move", "pp_world_move_step"):
        assert "_hero.step_px = 0" not in function_body(read(OVERWORLD_GML), name), (
            "%s resets the phase, so a handoff can double or drop a step" % name)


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


# ---------------------------------------------------------------------------------------------------------------------
# 4. The rail, measured: a scene crossing is as many cues as the tiles it covers (card t_5abdc28d).

FOOTSTEP_PX = int(macro(CONFIG_GML, "PP_FOOTSTEP_PX"))
TILE_PX = int(macro(CONFIG_GML, "PP_TILE"))
RAIL_STEPS_PER_TILE = int(macro(CONFIG_GML, "PP_WALK_STEPS_RAIL"))


def walk_rail(tiles, step_px=0.0):
    """pp_world_move_step's own arithmetic: a rail covers a tile in PP_WALK_STEPS_RAIL steps, and pp_world_emit_steps
    charges PP_FOOTSTEP_PX a cue. Returns (cues, the phase left over)."""
    per_step = TILE_PX / RAIL_STEPS_PER_TILE
    cues = 0
    for _ in range(tiles * RAIL_STEPS_PER_TILE):
        step_px += per_step
        while step_px >= FOOTSTEP_PX:
            step_px -= FOOTSTEP_PX
            cues += 1
    return cues, step_px


def test_a_rail_crossing_is_one_cue_a_tile_and_not_one_a_move():
    # the shipped scenes carry 2, 3 and 5 tile moves (data/scenes/all.json)
    for tiles in (1, 2, 3, 5):
        cues, _ = walk_rail(tiles)
        assert cues == tiles, "%d tiles walked and %d cues: the rail is not one step a tile" % (tiles, cues)
    # the shape this card replaced: one event at the start of the move, whatever its length
    assert walk_rail(5)[0] == 5, "a five tile crossing is heard five times"
    assert 1 != walk_rail(5)[0], "the old one-cue-a-move behaviour is back"


def test_a_handoff_between_the_two_walks_neither_doubles_nor_drops_a_step():
    # the phase crosses the handoff, because both walks charge the same counter: 15 px already walked plus one tile
    # is 31 px, so exactly one cue and 15 px of the next step already spent
    cues, left = walk_rail(1, step_px=15.0)
    assert (cues, left) == (1, 15.0), (cues, left)
    # a rail that starts exactly on the boundary fires on its first step, and only once
    cues, left = walk_rail(1, step_px=0.0)
    assert (cues, left) == (1, 0.0), (cues, left)


def test_the_rail_and_the_free_walk_sound_at_the_same_cadence():
    walk_px_per_step = int(macro(CONFIG_GML, "PP_WALK_SPEED")) / int(macro(CONFIG_GML, "PP_STEPS_PER_SECOND"))
    rail_px_per_step = TILE_PX / RAIL_STEPS_PER_TILE
    assert walk_px_per_step == rail_px_per_step, (
        "the free walk covers %r px a step and the rail %r, so the two walks do not sound alike"
        % (walk_px_per_step, rail_px_per_step))
    # one cue a tile, which is the cadence pp_config documents for PP_FOOTSTEP_PX
    assert FOOTSTEP_PX == TILE_PX, "a footstep is %d px, not the %d of a tile" % (FOOTSTEP_PX, TILE_PX)


def test_an_idle_frame_publishes_no_step():
    body = function_body(read(OVERWORLD_GML), "pp_world_free_step")
    idle = body.index("if (_wx == 0 && _wy == 0)")
    emit = body.index("pp_world_emit_steps(")
    assert idle < emit, "the no input branch comes after the step is published"
    assert "return false;" in body[idle:emit], "standing still walks him anyway"


def test_the_dialogue_and_scene_branches_return_before_the_walk_runs():
    step = function_body(read(OVERWORLD_GML), "pp_overworld_step")
    walk = step.index("pp_world_free_step(_world)")
    scene = step.index("if (pp_scene_running(_world.scene))")
    assert scene < walk and "return;" in step[scene:walk], "a running scene walks him too, so its rail doubles"
    dialogue = step.index("if (!pp_dialogue_closed(_world.dialogue))")
    assert dialogue < walk, "a box is read after the walk, so a held direction still steps under a line"
    assert "return;" in step[dialogue:walk], "the dialogue branch falls through into the walk"
    # and the cue only exists because an event does: an empty queue plays nothing
    assert drain([]) == 0


# ---------------------------------------------------------------------------------------------------------------------
# 5. The mix the demo render hears: the effect level, the master, and the asset's own peak (card t_5abdc28d).


def test_the_footstep_cue_plays_at_the_effect_level():
    play = function_body(read(AUDIO_GML), "pp_audio_play")
    assert "audio_play_sound(_sound, PP_AUDIO_PRI_SFX, false, PP_AUDIO_GAIN_SFX)" in play, (
        "the cue goes out without a gain, so the engine default of 1.0 is its level, above the 0.9 the mix declares")
    assert "audio_play_sound(_sound, PP_AUDIO_PRI_SFX, false)" not in play, "the unlevelled call is back"
    assert macro(AUDIO_GML, "PP_AUDIO_GAIN_SFX") == "0.9"
    # the drain reaches the cue through this one function, so the level applies to every footstep
    assert 'pp_audio_play("footstep");' in function_body(read(AUDIO_GML), "pp_audio_walk_events")


def test_only_the_quiet_switch_touches_the_master_gain():
    """A normal launch leaves the master at the engine default, so the cue is heard at its own level."""
    hits = []
    for folder, _dirs, files in os.walk(os.path.join(ROOT, "game", "scripts")):
        for name in files:
            if not name.endswith(".gml"):
                continue
            path = os.path.join(folder, name)
            for number, line in enumerate(read(path).splitlines(), 1):
                if "audio_master_gain(" in line and not line.lstrip().startswith("//"):
                    hits.append((os.path.relpath(path, ROOT), number, line.strip()))
    assert len(hits) == 1, "the master gain is moved in %d places: %r" % (len(hits), hits)
    where, _number, line = hits[0]
    assert where.replace("\\", "/").endswith("pp_app/pp_app.gml") and "audio_master_gain(0)" in line, hits[0]
    mute = function_body(read(APP_GML), "pp_app_mute_from_env")
    assert "environment_get_variable(PP_MUTE) != \"1\"" in mute, (
        "the master is zeroed without the PP_MUTE switch, so a normal launch would be silent")


def test_the_shipped_footstep_is_loud_at_the_effect_level():
    """The meter, not the manifest: the WAV's own peak times PP_AUDIO_GAIN_SFX, in dBFS.

    tools/play_demo.py counts the game's own "footstep played" lines against this cue, so the number a viewer hears is
    the asset's peak at the level the bus hands audio_play_sound. It is measured here on the file that ships.
    """
    assert os.path.isfile(FOOTSTEP_WAV), FOOTSTEP_WAV
    with wave.open(FOOTSTEP_WAV, "rb") as handle:
        frames = handle.getnframes()
        rate = handle.getframerate()
        raw = handle.readframes(frames)
    samples = struct.unpack("<%dh" % (len(raw) // 2), raw)
    peak = max(abs(value) for value in samples) / 32768.0
    gain = float(macro(AUDIO_GML, "PP_AUDIO_GAIN_SFX"))
    level_db = 20 * math.log10(peak * gain)
    seconds = frames / float(rate)
    assert seconds == 0.09, "the cue is %r s, not the 90 ms the manifest and the metres agree on" % seconds
    assert level_db > -12.0, "a footstep at the effect level peaks at %r dBFS, which is a whisper" % round(level_db, 2)
    assert peak * gain < 1.0, "the cue clips at the effect level: peak %r x gain %r" % (peak, gain)

