"""Tests for the TALK turn count and the S6 voice turn (card t_770c838e).

The card's measurement was `meta.talk_turns_onscreen` 3, labelled inferred, because no file recorded how many turns a
finished capture showed. Two things are pinned here:

  * one line per reply board (`PP: talk shown`, written by pp_talk_turn_shown) and the two needles a count may be read
    with, so an older recording is measured by its pick lines and a new one by the shown line, and the needle is named
    either way;
  * the S6 voice turn's own numbers: the key is held longer than the box's floor, and the typed fallback spells the
    tape row the transcript would have carried, so both legs of one turn reach the same answer;
  * the Percy tape rows the voice turn needs, held to the box's rules (drawable lines, the judge's own deltas).

Nothing here launches the game or opens a window: the capture and the game are read, not run.

Run: python -m pytest tests/test_talk_turns.py -q
"""

from __future__ import annotations

import json
import os
import re

import pytest

pytestmark = pytest.mark.windows_only

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tools", "capture_talk_fight.py")
LOG = os.path.join(ROOT, "build", "first_fight_talk_game.log")
GAME_SCRIPTS = os.path.join(ROOT, "game", "scripts")


def load_tool():
    import capture_talk_fight

    assert os.path.isfile(TOOL), "tools/capture_talk_fight.py is missing"
    return capture_talk_fight


def read(path):
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return handle.read()


def data(name):
    with open(os.path.join(ROOT, "data", name), "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


# ---------------------------------------------------------------------------------------------------------------------
# 1: the line a capture is counted by

def test_the_shown_line_parses():
    tool = load_tool()
    assert tool.parse_shown("PP: talk shown, turn 4, via live, npc navy_sailor") == {
        "turn": 4, "via": "live", "npc": "navy_sailor"}
    assert tool.parse_shown("PP: talk shown, turn 1, via pick, npc ") == {
        "turn": 1, "via": "pick", "npc": ""}
    assert tool.parse_shown("PP: talk shown, the line this build never writes") is None
    assert tool.parse_shown("PP: talk pick, option 0, effect soften, mercy 20, trust 1") is None


def test_a_recording_without_the_shown_line_is_counted_by_its_pick_lines():
    """The 2026-10-24 take predates the shown line, and its count is still measured, not guessed."""
    tool = load_tool()
    lines = read(LOG).splitlines()
    turns, needle = tool.talk_turns_on_screen(lines)
    picks = [line for line in lines if line.strip().startswith("PP: talk pick")]
    assert needle == "PP: talk pick"
    assert len(turns) == len(picks) == 3
    assert [entry["turn"] for entry in turns] == [1, 2, 3]


def test_a_recording_with_the_shown_line_is_counted_by_it_and_names_the_live_turn():
    """Four turns, one of them spoken: the count the card wants to grow past three, read from the shown lines."""
    tool = load_tool()
    lines = [
        "PP: talk open, 4 options, mercy 0, trust 1",
        "PP: talk pick, option 0, effect soften, mercy 20, trust 1",
        "PP: talk shown, turn 1, via pick, npc navy_sailor",
        "PP: talk shown, turn 2, via pick, npc navy_sailor",
        "PP: talk shown, turn 3, via pick, npc navy_sailor",
        "PP: talk pick, option 3, effect live, mercy 60, trust 3",
        "PP: talk shown, turn 4, via live, npc navy_sailor",
    ]
    turns, needle = tool.talk_turns_on_screen(lines)
    assert needle == "PP: talk shown"
    assert len(turns) == 4
    assert [entry["via"] for entry in turns] == ["pick", "pick", "pick", "live"]


def test_an_empty_log_is_counted_as_no_turns():
    tool = load_tool()
    turns, needle = tool.talk_turns_on_screen([])
    assert turns == []
    assert needle == "PP: talk pick"


# ---------------------------------------------------------------------------------------------------------------------
# 2: the voice turn's own numbers, from the data they must agree with

def test_the_voice_key_is_held_longer_than_the_box_refuses():
    """A hold under voice.hold_steps_min is refused with the low blip, so the capture must hold past it."""
    tool = load_tool()
    live = data("talk_live.json")
    floor_steps = int(live["voice"]["hold_steps_min"])
    assert tool.MIC_VOICE_HOLD_S * 60.0 > floor_steps, (
        "the capture holds the voice key for %.2f s, which is %.0f steps at 60, under the box's %d step floor"
        % (tool.MIC_VOICE_HOLD_S, tool.MIC_VOICE_HOLD_S * 60.0, floor_steps))
    assert tool.MIC_VOICE_WAIT_S * 60.0 > int(live["timings"]["voice_wait_steps"]), (
        "the capture waits under the buffer wait the box itself allows")


def test_the_typed_fallback_spells_the_tape_transcript_it_replaces():
    """Both legs of the voice turn must reach the same recorded exchange, or the fallback answers a different turn."""
    tool = load_tool()
    tape = data("talk_live_tape.json")
    first = tape["hear"][0]
    assert "enemy" not in first, "the first transcript is the sailor take and names no encounter"
    assert tool.MIC_TYPED_LINE == first["transcript"]


def test_the_voice_key_is_a_key_the_scripts_may_send():
    tool = load_tool()
    import capture_title

    assert "f5" in capture_title.KEY_CODES
    assert "period" in capture_title.KEY_CODES
    assert tool.MIC_KEY_NAMES[" "] == "space"
    for name in tool.MIC_KEY_NAMES.values():
        assert name in capture_title.KEY_CODES


# ---------------------------------------------------------------------------------------------------------------------
# 3: the game's emitter, once, from every door a reply is handed to the screen

def test_the_shown_line_is_written_in_one_place_and_called_from_every_door():
    body = read(os.path.join(GAME_SCRIPTS, "pp_battle_text", "pp_battle_text.gml"))
    assert body.count("function pp_talk_turn_shown(") == 1
    assert body.count('show_debug_message("PP: talk shown, turn "') == 1
    doors = {
        "authored pick": ("pp_battle_text/pp_battle_text.gml", 'pp_talk_turn_shown(_battle, "pick"'),
        "live answer": ("pp_talk_live/pp_talk_live.gml", 'pp_talk_turn_shown(_battle, "live"'),
        "scene answer": ("pp_talk_persona/pp_talk_persona.gml", 'pp_talk_turn_shown(_state, "scene"'),
        "persona answer": ("pp_talk_persona/pp_talk_persona.gml", 'pp_talk_turn_shown(_state, "persona"'),
    }
    for name, (relative, needle) in doors.items():
        text = read(os.path.join(GAME_SCRIPTS, *relative.split("/")))
        assert needle in text, "the %s does not write the shown line" % name
    # The reader the count depends on keeps its shape, so a rename in the game cannot leave the tool counting nothing.
    tool = load_tool()
    match = re.search(r'PP: talk shown, turn " \+ string\(_state.talk_shown\)', body)
    assert match, "the shown line no longer starts with the turn number the pattern reads"
    assert tool.parse_shown("PP: talk shown, turn 2, via pick, npc percy")["turn"] == 2


# ---------------------------------------------------------------------------------------------------------------------
# 5: the tool's own safety, so a check cannot destroy the evidence it measures

def test_a_failed_check_writes_beside_the_evidence_and_never_over_it():
    """`--check` on an older recording must not replace the passing report with a failing one, and the report must say
    which file it wrote, because the print at the end used to name the evidence path whatever happened."""
    source = read(TOOL)
    assert 'written = VERIFY_PATH' in source
    assert 'written = stem + "_failed.json"' in source
    assert 'print("P: wrote %s" % (report.get("written_to") or VERIFY_PATH))' in source


def test_the_picture_checks_ask_for_ffmpeg_instead_of_the_lazy_global():
    """play_demo.FFMPEG stays None until the getter fills it, so reading it directly killed every check with a
    TypeError before a single number was scored."""
    source = read(TOOL)
    assert "play_demo.ffmpeg_path()" in source
    assert "cap.ffprobe_path(play_demo.FFMPEG)" not in source
    assert "cap.extract_frame(play_demo.FFMPEG" not in source


def test_the_percy_voice_row_and_the_percy_exchange_are_one_turn():
    tape = data("talk_live_tape.json")
    hear = [row for row in tape["hear"] if row.get("enemy") == "percy"]
    exchanges = [row for row in tape["exchanges"] if row.get("enemy") == "percy"]
    assert len(hear) == 1 and len(exchanges) == 1, "the percy fight needs exactly one transcript and one exchange"
    assert hear[0]["transcript"] == exchanges[0]["line"], (
        "the transcript the box fills and the line the tape answers must be the same line")
    assert exchanges[0].get("authored") is True, "the row says it is authored, not captured"
    assert exchanges[0]["answer"]["origin"] == "fallback", "no model produced this row, so it claims none"


def test_talking_can_win_the_percy_fight_the_card_names():
    """The card's line is 'talking win the encounter', so the data has to allow it: trust per talk times the talks
    needed must clear the gate the SPARE command tests, and the encounter must carry the spare flags the demo reads."""
    encounters = data(os.path.join("encounters", "all.json"))["encounters"]
    percy = [row for row in encounters if row.get("id") == "percy"][0]
    enemy = [row for row in data(os.path.join("enemies", "all.json"))["enemies"]
             if row.get("id") == "percy"][0]
    per_talk = int(percy["trust_per_talk"])
    gate = int(enemy["trust_to_spare"])
    assert per_talk >= 1 and gate >= per_talk, "one talk must be able to move trust and the gate must be reachable"
    talks = max(1, -(-gate // per_talk))
    assert talks <= 4, "the card's four turn fight must be enough to open the gate, and it needs %d" % talks
    assert percy["talk_mercy"]["soften"] > 0
    assert "percy_spared" in percy["flags_on_spare"] and "demo_complete" in percy["flags_on_spare"]
    assert percy["win_dialogue_spare"] and percy["epilogue_scene"], "the spared ending has to be a scene the game can run"


def test_the_percy_answer_obeys_the_box_and_the_judge_map():
    tape = data("talk_live_tape.json")
    judge = data(os.path.join("talk", "sailor_judge.json"))
    allowed = {}
    for _effect, row in judge["verdicts"].items():
        allowed.setdefault(row["verdict"], set()).add(row["will_delta"])
    row = [entry for entry in tape["exchanges"] if entry.get("enemy") == "percy"][0]["answer"]
    assert row["verdict"] in allowed
    assert row["will_delta"] in allowed[row["verdict"]]
    assert 1 <= len(row["reply"]) <= 3
    alphabet = re.search(r'function pp_font_glyphs\(\)\s*\{\s*return\s*"((?:[^"\\]|\\.)*)"',
                         read(os.path.join(GAME_SCRIPTS, "pp_font", "pp_font.gml")))
    assert alphabet
    glyphs = alphabet.group(1)
    for line in row["reply"]:
        assert 1 <= len(line) <= 28, "%r is longer than the box's 28 columns" % line
        assert all(character in glyphs for character in line), "%r carries a glyph the sheet cannot draw" % line
