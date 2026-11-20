"""Pins for card t_f2708edc: a demo take that stalls in one room is failed loudly, by the state it never reached.

What these tests hold down, and why each one earns its place:
  1. `checks.must_reach` is a states list and not a wish: the validator refuses an empty list, a row that is not a
     string, and a non object `checks`, so a needle no log line could satisfy is stopped before the game is launched;
  2. the shipped script's needles are lines the game already has a name for. Every row of data/demo/run_002.json's
     `must_reach` is asserted against the GML that builds it (pp_save, pp_talk_persona, pp_app, pp_credits), so the
     take cannot be held to a line nothing writes (that is the defect the old unmeetable S4 row measured: a beat no
     build could ever print). Card t_23737adc grew this list from two rows to four when the quay only route took the
     office, the pass, the boarding and the ship off the tape: Percy's handoff and the spare credits are the states
     the route really passes through now;
  3. the replay keeps a missed required marker apart from its soft markers, because a marker that is an accelerator
     may fall back to its step while a marker that is a state the card asks for may not;
  4. a finished take whose sidecar says a required state was never reached FAILS with that state named, and a take
     whose sidecar carries no record of a required state FAILS rather than measuring UNMEASURED: the absence of the
     record is not a pass;
  5. a rebuilt track with no footstep segment FAILS when the script asks for footsteps, because the walk is then
     missing from the delivered sound however many cues the log counted.

Run: python -m pytest tests/test_play_demo_states.py -q
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
GAME_FRAME_ONE = os.path.join(ROOT, "output", "nes_title_frame.png")
GAME_FRAME_TWO = os.path.join(ROOT, "output", "bg_battle_deck_night_frame.png")
SCRIPT_002 = os.path.join(ROOT, "data", "demo", "run_002.json")
QUAY = "PP: autosave, southampton_town_quay"
MORGAN = "PP: talk scene open, npc morgan"
OFFICE = "PP: autosave, quay_dock_office"
# Card t_23737adc: the two states the quay only take adds after Morgan's spare. PERCY is the line pp_app.gml:904 writes
# when the route parks on a player step, which is the handoff S5 is named after; CREDITS is the line pp_credits.gml:237
# writes when the spare roll starts, which is the ending the route has instead of the ship's forced defeat.
PERCY = "PP route: step percy"
CREDITS = "PP credits: enter, variant spare"
WIDTH, HEIGHT, FPS = 768, 720, 60


def load_tool(name: str):
    path = os.path.join(TOOLS, name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def demo_module():
    """play_demo with its drawing path available, or a skip when this host cannot run it at all.

    Card TEST-CLASSIFY-33: tools/play_demo.py reaches tools/capture_title.py, which binds ctypes.windll at module
    level, and it needs ffmpeg to measure a frame. Both are capabilities of the machine, not inputs this repository
    carries.
    """
    if sys.platform != "win32":
        pytest.skip("Windows host only: play_demo reaches capture_title, which binds ctypes.windll")
    demo = load_tool("play_demo")
    try:
        if not demo.ffmpeg_path():
            pytest.skip("ffmpeg is not installed on this machine, so no frame can be read")
    except demo.PlatformUnavailable as error:
        pytest.skip("the drawing path is not importable here: %s" % error)
    return demo


def read_json(path: str):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def base_script(min_seconds=30.0):
    """A script with the fields validate_script and verify_video read, short enough to keep a fixture cheap."""
    return {"version": 1, "name": "states", "clock": {"fps": FPS, "max_steps": 3600},
            "seeds": {"title_flash": 1}, "game": {"exe": "PrimordialParadox.exe",
                                                  "window_title": "Primordial Paradox"},
            "record": {"min_seconds": min_seconds, "fps": FPS, "width": WIDTH, "height": HEIGHT, "scale": 3,
                       "out": "build/_states_test.mp4"},
            "checks": {}, "events": [{"id": "e01", "step": 0, "kind": "note", "beat": 1, "note": "a beat"}]}


def build_take(demo, out_path):
    """Two committed game frames joined into one short mp4 at the recorder's frame, by ffmpeg."""
    cap = demo.capture_module()
    arguments = []
    for png in (GAME_FRAME_ONE, GAME_FRAME_TWO):
        arguments += ["-loop", "1", "-framerate", str(FPS), "-t", "2.0", "-i", png]
    graph = ("[0:v]scale=%d:%d:flags=neighbor,setsar=1[v0];[1:v]scale=%d:%d:flags=neighbor,setsar=1[v1];"
             "[v0][v1]concat=n=2:v=1:a=0[out]" % (WIDTH, HEIGHT, WIDTH, HEIGHT))
    arguments += ["-filter_complex", graph, "-map", "[out]", "-r", str(FPS), "-c:v", "libx264",
                  "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p", str(out_path)]
    ok, note = cap.run_ffmpeg(demo.ffmpeg_path(), arguments, timeout=300)
    assert ok, "ffmpeg could not build the test take: %s" % note
    return str(out_path)


@pytest.fixture(scope="module")
def take(tmp_path_factory):
    demo = demo_module()
    work = tmp_path_factory.mktemp("states_take")
    return {"demo": demo, "video": build_take(demo, work / "take.mp4")}


def sidecar(must_reach):
    return {"beats": {}, "cues": {"footsteps": 0}, "talk": {}, "must_reach": must_reach}


# ---------------------------------------------------------------------------------------------------------------------
# 1 and 2: the states list is validated, and the shipped script's states are lines the game already has names for

def test_the_validator_refuses_a_states_list_that_could_never_be_satisfied():
    demo = demo_module()
    for bad, why in (({"must_reach": []}, "an empty list"),
                     ({"must_reach": OFFICE}, "a bare string"),
                     ({"must_reach": [OFFICE, ""]}, "an empty row"),
                     ({"must_reach": [7]}, "a row that is not a string")):
        script = base_script()
        script["checks"] = bad
        problems = demo.validate_script(script)
        assert problems, "%s was accepted" % why


def test_the_validator_accepts_a_states_list_of_log_lines():
    demo = demo_module()
    script = base_script()
    script["checks"] = {"must_reach": [OFFICE, "PP: autosave, southampton_town_quay"]}
    assert demo.validate_script(script) == []


def test_the_shipped_script_names_states_the_game_prints():
    """A needle no build writes would make the take unmeetable by construction, which is the S4 defect over again.

    The check is against the sources that print the lines and not against a marker table: the quay needle is the entry
    autosave's own line (pp_save.gml) and the Morgan needle is the talk panel's open line (pp_talk_persona.gml). The
    card's own office needle is asserted NOT to be in the shipped list, because the dock office left the route at
    commit 28d407a2 and a take that names it could never pass; the note beside the list says when to add it back.
    """
    demo = demo_module()
    script = read_json(SCRIPT_002)
    needles = script["checks"]["must_reach"]
    assert needles == [QUAY, MORGAN, PERCY, CREDITS], needles
    assert OFFICE not in needles, "a state the route no longer reaches would red every take by construction"
    save_gml = open(os.path.join(ROOT, "game", "scripts", "pp_save", "pp_save.gml"), encoding="utf-8").read()
    assert '"PP: autosave, " + string(_map)' in save_gml, "the quay needle is not built by pp_save.gml"
    talk_gml = open(os.path.join(ROOT, "game", "scripts", "pp_talk_persona", "pp_talk_persona.gml"),
                    encoding="utf-8").read()
    assert '"PP: talk scene open, npc " + _state.scene_npc' in talk_gml, (
        "the Morgan needle is not built by pp_talk_persona.gml")
    app_gml = open(os.path.join(ROOT, "game", "scripts", "pp_app", "pp_app.gml"), encoding="utf-8").read()
    assert 'waits for the player on the map"' in app_gml, "the Percy needle is not built by pp_app.gml"
    credits_gml = open(os.path.join(ROOT, "game", "scripts", "pp_credits", "pp_credits.gml"), encoding="utf-8").read()
    assert '"PP credits: enter, variant " + _variant' in credits_gml, (
        "the credits needle is not built by pp_credits.gml")
    assert demo.validate_script(script) == []


# ---------------------------------------------------------------------------------------------------------------------
# 3: the replay keeps a required miss apart from its soft markers

def test_a_missed_required_marker_is_recorded_as_a_miss_and_a_soft_one_is_not():
    demo = demo_module()
    script = base_script()
    script["checks"] = {"must_reach": [OFFICE]}
    script["events"] = [{"id": "e01", "step": 0, "kind": "note", "beat": 1, "note": "the office beat",
                         "marker": OFFICE},
                        {"id": "e02", "step": 0, "kind": "note", "beat": 2, "note": "an accelerator",
                         "marker": "PP: music PP-02 requested"}]
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False) as handle:
        handle.write("PP title: intro started\n")
        log_path = handle.name
    try:
        replay = demo.Replay(script, 0, log_path, lambda vk: None)
        assert replay.required == {OFFICE}
        failures = replay.run(0)
    finally:
        os.unlink(log_path)
    assert any(OFFICE in line for line in failures), failures
    assert replay.required_misses == [OFFICE], replay.required_misses
    assert any("PP: music PP-02 requested" in line for line in failures), failures


# ---------------------------------------------------------------------------------------------------------------------
# 4: a take that never reached the state fails on the state's name, from the sidecar alone

@pytest.mark.windows_only
def test_a_take_that_never_reached_the_state_fails_naming_it(take):
    demo, video = take["demo"], take["video"]
    script = json.loads(json.dumps(base_script(3.0)))
    script["checks"] = {"must_reach": [OFFICE]}
    cues = sidecar([{"needle": OFFICE, "found": False, "line": ""}])
    ok, report = demo.verify_video(video, script, cues=cues)
    assert ok is False, "a take whose sidecar says the office was never reached must not pass"
    line = report["checks"]["must_reach"]
    assert line.startswith("FAIL") and OFFICE in line, line


@pytest.mark.windows_only
def test_a_take_with_no_record_of_the_state_fails_instead_of_measuring_unmeasured(take):
    demo, video = take["demo"], take["video"]
    script = json.loads(json.dumps(base_script(3.0)))
    script["checks"] = {"must_reach": [OFFICE]}
    ok, report = demo.verify_video(video, script, cues=sidecar([]))
    assert ok is False, "a required state with no record beside the take is not a pass"
    line = report["checks"]["must_reach"]
    assert line.startswith("FAIL") and "no record" in line, line


@pytest.mark.windows_only
def test_a_take_that_reached_the_state_passes_that_row(take):
    demo, video = take["demo"], take["video"]
    script = json.loads(json.dumps(base_script(3.0)))
    script["checks"] = {"must_reach": [OFFICE]}
    cues = sidecar([{"needle": OFFICE, "found": True, "line": OFFICE}])
    _ok, report = demo.verify_video(video, script, cues=cues)
    line = report["checks"]["must_reach"]
    assert line.startswith("PASS") and OFFICE in line, line


# ---------------------------------------------------------------------------------------------------------------------
# 5: the rebuilt track has to carry the footstep the script asks for

@pytest.mark.windows_only
def test_a_rebuilt_track_with_no_footstep_fails_when_the_script_asks_for_walking(take):
    demo, video = take["demo"], take["video"]
    script = json.loads(json.dumps(base_script(3.0)))
    script["checks"] = {"required_footsteps": 8}
    audio = {"source": demo.AUDIO_SOURCE_RECONSTRUCTED,
             "segments": [{"cue": "footstep", "in": 3.6, "out": 3.7}]}
    _ok, report = demo.verify_video(video, script, cues=sidecar([]), audio=audio)
    assert report["checks"]["audio_cues"].startswith("PASS"), report["checks"]["audio_cues"]

    silent = {"source": demo.AUDIO_SOURCE_RECONSTRUCTED, "segments": [{"cue": "text_blip_b", "in": 4.0}]}
    ok, report = demo.verify_video(video, script, cues=sidecar([]), audio=silent)
    assert ok is False
    assert report["checks"]["audio_cues"].startswith("FAIL"), report["checks"]["audio_cues"]
