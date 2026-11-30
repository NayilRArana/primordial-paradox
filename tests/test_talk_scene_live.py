"""THE SCENE CHAT'S OWN CLOCKS AND ITS OWN READER (card t_330b12ce).

The S5 office exchange used to have one answer path: the recorded turn in data/meta_bake.json, applied the moment the
player pressed ENTER. This card gave the same box a live path, and a live path has three things a recorded turn does
not: a wait for the engine's audio buffer, a transcription with its own budget, and an answer that has to arrive before
a cutscene can move on. This file proves those three, and it proves the shape of the bridge call the clerk answers
through.

Sources this file measures, never restates:

    data/talk_live.json                        the four clocks, the two fallback rows, the voice note
    data/talk_personas.json                    the dock clerk's card, its effects list and its bake flag
    data/schemas/talk_personas.schema.json     the published shape, including effects and bake
    game/scripts/pp_talk_live/pp_talk_live.gml         the clocks, the wait, the routing, the event
    game/scripts/pp_talk_persona/pp_talk_persona.gml   pp_talk_scene_*: the scene's reader and its draw
    game/objects/obj_pp_game/Other_62,69,73.gml        the three events that deliver an answer and a take
    tools/talk_scene_live.py                   the mirror this file holds the GML to
    tools/talk_scene_probe.py                  the manual test that makes the real localhost call
    tools/ai_bridge.py                         build_task: the effects list and the cache key

What is proven:

  1. the clocks exist, are data-driven, and each has a floor in GML that the data value clears;
  2. the scene's answer budget is shorter than the fight's, and a transcription is shorter than an answer;
  3. a released take whose buffer has not arrived waits, and a recorder that never reports costs a note not a wedge;
  4. the take is handed to the box that owns it, and a late take sends exactly one transcription;
  5. an answer arriving while the box is back in entry is not dropped (the id decides, then the stage);
  6. a scene state's request and answer go through the scene's own functions, never the fight's;
  7. every failure path lands on the visible fallback, with the note and the source label;
  8. the rows are two of 28 plus a verdict row, and every row is drawable on pp_font's own alphabet;
  9. the mirror and the GML agree on the clocks, the strings and the stage machine;
 10. the clerk's card widens the effects to the judge's own words, and a card without them keys exactly as before;
 11. the probe refuses a host that is not loopback;
 12. the project still makes exactly two network calls, both in pp_talk_live.gml.

No test here makes a network call, writes a tracked file or needs a key. tools/talk_scene_probe.py is where a real
call is made, on purpose, by hand.
"""

from __future__ import annotations

import json
import os
import re

import pytest

import ai_bridge
import talk_scene_live as scene

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "talk_live.json")
PERSONAS = os.path.join(ROOT, "data", "talk_personas.json")
GML = os.path.join(ROOT, "game", "scripts", "pp_talk_live", "pp_talk_live.gml")
PERSONA_GML = os.path.join(ROOT, "game", "scripts", "pp_talk_persona", "pp_talk_persona.gml")
OBJECTS = os.path.join(ROOT, "game", "objects", "obj_pp_game")
PROBE = os.path.join(ROOT, "tools", "talk_scene_probe.py")

CLERK = "nye"
PLATE = "NYE"


# ---------------------------------------------------------------------------------------------- helpers


def read(path):
    with open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def load(path):
    with open(path, "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def gml_function(text, name):
    start = text.find("function %s(" % name)
    assert start >= 0, "%s is not defined" % name
    end = text.find("\n}", start)
    assert end > start, "%s has no closing brace at column 0" % name
    return text[start:end + 2]


@pytest.fixture(scope="module")
def data():
    return scene.load(ROOT)


@pytest.fixture(scope="module")
def doc():
    return load(DATA)


@pytest.fixture(scope="module")
def personas():
    return {row["id"]: row for row in load(PERSONAS)["personas"]}


# ----------------------------------------------------------------------------------------- 1. the clocks


def test_the_four_clocks_are_data_and_clear_their_own_floors(doc):
    timings = doc["timings"]
    for key in ("timeout_steps", "scene_timeout_steps", "hear_timeout_steps", "voice_wait_steps"):
        assert isinstance(timings.get(key), int), "%s is not a whole number of steps" % key
    assert doc["version"] == 2, "the clocks were added to the file, so its version is 2"
    # The floor in GML is the last resort, so it must sit under the data value or a data edit could never fire.
    assert timings["scene_timeout_steps"] >= 60
    assert timings["hear_timeout_steps"] >= 30
    assert timings["voice_wait_steps"] >= 15


def test_the_floors_are_in_the_one_loader(doc):
    body = gml_function(read(GML), "pp_talk_live_data")
    assert "if (_d.scene_timeout_steps < 60) _d.scene_timeout_steps = 420;" in body
    assert "if (_d.hear_timeout_steps < 30) _d.hear_timeout_steps = 180;" in body
    assert "if (_d.voice_wait_steps < 15) _d.voice_wait_steps = 60;" in body
    assert "if (_d.timeout_steps < 60) _d.timeout_steps = 780;" in body, "the fight's own floor moved"
    for key in ("scene_timeout_steps", "hear_timeout_steps", "voice_wait_steps"):
        assert '_t, "%s"' % key in body, "%s is not read out of the timings block" % key
    assert doc["timings"]["scene_timeout_steps"] == 420
    assert doc["timings"]["hear_timeout_steps"] == 180
    assert doc["timings"]["voice_wait_steps"] == 60


def test_a_cutscene_waits_less_than_a_fight(doc):
    timings = doc["timings"]
    assert timings["scene_timeout_steps"] < timings["timeout_steps"], (
        "a cutscene got the fight's whole budget, so a dead bridge would hold the shot")
    assert timings["hear_timeout_steps"] < timings["scene_timeout_steps"], (
        "a transcription may outlast the answer budget it feeds")
    assert 420 / 60.0 > 6.0, "the scene budget must exceed the bridge's own 6 s deadline or every answer is a fallback"
    body = gml_function(read(GML), "pp_talk_live_timeout_steps")
    assert "pp_talk_live_is_scene(_battle)" in body and "_d.scene_timeout_steps" in body
    assert "_d.timeout_steps" in body, "the fight's budget was dropped from the chooser"
    wait = gml_function(read(GML), "pp_talk_live_step_wait")
    assert "pp_talk_live_timeout_steps(_battle)" in wait, (
        "the wait step still compares against one budget for every box")


# ---------------------------------------------------------------------------------- 2. the buffer wait


def test_a_released_take_waits_for_the_engine_buffer():
    listen = gml_function(read(GML), "pp_talk_live_step_listen")
    assert "if (_steps < _d.voice_hold_min)" in listen, "the brush-past floor is gone"
    assert "if (is_undefined(_buffer))" in listen, (
        "the release still treats a buffer that has not arrived as a failure")
    assert "_battle.live_voice_wait = 1;" in listen, "the release does not mark the take as waiting"
    # The floor is checked first and it returns, so an under-floor take never reaches the wait.
    assert listen.index("_d.voice_hold_min") < listen.index("is_undefined(_buffer)")
    assert listen.count("pp_talk_live_send_hear(") == 1, "the release sends from more than one place"


def test_a_recorder_that_never_reports_costs_a_note_not_a_wedge(doc):
    entry = gml_function(read(GML), "pp_talk_live_step_entry")
    assert "if (_battle.live_voice_wait > 0)" in entry
    assert "_battle.live_voice_wait > _d.voice_wait_steps" in entry, "the wait has no ceiling"
    assert "_battle.live_note = _d.voice_note;" in entry
    assert "_battle.live_voice_channel = -1;" in entry, "a dead recorder leaves the channel open"
    assert entry.index("_battle.live_voice_wait > 0") < entry.index("pp_pressed(\"live_voice\")"), (
        "the box keeps listening while it is waiting for a buffer")
    assert doc["timings"]["voice_wait_steps"] == 60


def test_the_take_goes_to_the_box_that_owns_it():
    event = read(os.path.join(OBJECTS, "Other_73.gml"))
    assert "pp_talk_live_voice_event(_buffer)" in event
    finder = gml_function(read(GML), "pp_talk_live_voice_event")
    assert "pp_talk_live_open_boxes()" in finder, "the event assumes the fight owns the microphone"
    assert "pp_talk_live_voice_recorded(_box, _buffer)" in finder
    assert "dropped" in finder, "a take no box asked for is kept or crashes instead of being dropped"


def test_a_late_take_sends_exactly_one_transcription():
    body = gml_function(read(GML), "pp_talk_live_voice_recorded")
    assert "if (_battle.live_voice_wait > 0)" in body
    assert "_battle.live_voice_wait = 0;" in body, "the wait is not cleared, so the take would resend"
    assert 'if (_battle.live_stage == "entry")' in body, (
        "a box the player closed still sends a transcription")
    assert body.count("pp_talk_live_send_hear(") == 1
    assert body.index("_battle.live_voice_wait = 0;") < body.index("pp_talk_live_send_hear(")


# -------------------------------------------------------------------------------------- 3. the reader


def test_an_answer_in_the_entry_stage_is_not_dropped():
    async_body = gml_function(read(GML), "pp_talk_live_async")
    assert 'if (_battle.live_stage != "wait" && _battle.live_pending != "hear") return false;' in async_body, (
        "the handler demands the wait stage, which is the state a /hear answer never arrives in")
    assert async_body.index("ds_map_find_value(async_load, \"id\")") < async_body.index('!= "wait"'), (
        "the stage is checked before the id")
    assert 'if (_pending == "hear") return pp_talk_live_hear_answer(_battle, _doc);' in async_body, (
        "a transcript is handed to the answer path and read as a reply")
    persona = gml_function(read(PERSONA_GML), "pp_talk_persona_async")
    assert "_pending" in persona and "pp_talk_live_hear_answer(_state, _doc)" in persona, (
        "the persona box drops a transcript")


def test_a_scene_state_has_its_own_request_and_its_own_answer():
    ask = gml_function(read(GML), "pp_talk_live_request")
    assert "pp_talk_live_is_scene(_battle)" in ask
    assert "pp_talk_scene_request(_battle)" in ask
    answer = gml_function(read(GML), "pp_talk_live_answer")
    assert "pp_talk_scene_answer(_battle, _doc, _via)" in answer
    # Before the scene branch is checked, no fight answer may have been applied: the scene returns, so the meter is
    # never moved by a cutscene line.
    assert answer.index("pp_talk_scene_answer(") < answer.index("_battle.talk_mercy")
    scene_gml = read(PERSONA_GML)
    for name in ("pp_talk_scene_request", "pp_talk_scene_answer_clean", "pp_talk_scene_answer",
                 "pp_talk_scene_async", "pp_talk_scene_fallback", "pp_talk_scene_rows"):
        assert "function %s(" % name in scene_gml
    alias = gml_function(scene_gml, "pp_talk_scene_async")
    assert "return pp_talk_live_async(_state);" in alias, "the scene opened a second answer reader"


def test_the_request_is_the_persona_shape_and_keeps_the_old_lines_home():
    body = gml_function(read(PERSONA_GML), "pp_talk_scene_request")
    for field in ("persona:", "player_text:", "turn:"):
        assert field in body, "the scene body is missing %s, so the bridge reads it differently" % field
    assert "_body.history = _history;" in body, "the earlier replies are not carried into the request"
    assert "scene_history" in body
    assert "scene_said" not in body, "the player's earlier lines are being sent, which the fight talk never does"
    payload = scene.request_body(CLERK, "my name is nayil", [{"reply": ["A"], "verdict": "unmoved"}])
    assert payload["turn"] == 2 and payload["history"], "the turn counter ignores the history it is given"


# ---------------------------------------------------------------------------------- 4. failures land


def test_every_failure_lands_on_the_visible_fallback():
    body = gml_function(read(PERSONA_GML), "pp_talk_scene_answer")
    for via in ("timeout", "transport_error", "send_failed", "refused"):
        assert '"%s"' % via in body, "%s does not reach the fallback" % via
    assert "_answer = pp_talk_scene_fallback();" in body
    assert "_state.live_note = _d.fallback_note;" in body, "the fallback is silent"
    assert '"fallback"' in body, "the fallback row is not labelled"
    assert "source " in body, "the log does not say where the words came from"


def test_a_failure_answer_is_not_read_as_the_character():
    """A tape miss says YOU ARE NOT ON THE LIST. In a dead-bridge scene the clerk would be putting words in the
    model's mouth, so the scene throws the document away for a failed via and shows its own two rows."""
    model = scene.SceneBox(scene.load(ROOT), npc=CLERK, plate=PLATE)
    miss = {"reply": ["YOU ARE NOT ON", "THE LIST."], "verdict": "unmoved", "source": "fallback"}
    answer = model.answer(miss, "timeout")
    assert answer["reply"] == ["THE LINE DID NOT", "CARRY. SAY IT AGAIN."], "a timeout rendered the tape miss"
    assert model.note == "NO ANSWER. SAY IT AGAIN."
    good = model.answer({"reply": ["NAYIL. N A Y I L."], "verdict": "persuaded", "source": "open-weights"}, "live")
    assert good["verdict"] == "persuaded"
    assert model.note == "", "the fallback note outlived the fallback it belonged to"


# --------------------------------------------------------------------------------------- 5. the rows


def test_the_rows_are_two_of_twenty_eight_and_a_verdict(doc):
    data = scene.load(ROOT)
    assert data["cols"] == 28 and data["rows_shown"] == 2
    answer = {"reply": ["NAYIL. N A Y I L.", "THE BOOK IS WAITING."], "verdict": "persuaded",
              "mood": "calm", "hint": "", "source": "open-weights"}
    rows = scene.render(PLATE, answer, data)
    assert rows == ["* NAYIL. N A Y I L.", "* THE BOOK IS WAITING.", "* NYE IS PERSUADED."], rows
    assert all(len(row) <= 2 + data["cols"] for row in rows), "a row is wider than the box"
    for row in rows:
        assert scene.drawable(row), "%r is not drawable on the 8x8 sheet" % row


def test_a_long_reply_line_is_cut_at_a_space_not_mid_word():
    data = scene.load(ROOT)
    answer = scene.clean_answer({"reply": ["THE HARBOUR MASTER READS THE BOOK EVERY MORNING BEFORE THE GATE"],
                                "verdict": "unmoved", "source": "open-weights"}, data)
    assert len(answer["reply"][0]) <= data["cols"]
    assert not answer["reply"][0].endswith(" ")
    last = answer["reply"][0].rsplit(" ", 1)[-1]
    assert last in "THE HARBOUR MASTER READS THE BOOK EVERY MORNING BEFORE THE GATE", last


def test_an_undrawable_or_empty_answer_is_refused_not_printed():
    data = scene.load(ROOT)
    for doc in ({}, {"reply": []}, {"reply": ["\u0391\u0392\u0393"]}, {"reply": ["   "]}):
        assert scene.clean_answer(doc, data) is None, doc
    assert scene.clean_answer(None, data) is None


def test_the_verdict_word_reads_both_shapes():
    data = scene.load(ROOT)
    assert scene.clean_answer({"reply": ["A"], "effect": "soften", "source": "bake"}, data)["verdict"] == "persuaded"
    assert scene.clean_answer({"reply": ["A"], "effect": "setback", "source": "bake"}, data)["verdict"] == "angered"
    assert scene.clean_answer({"reply": ["A"], "verdict": "unmoved", "source": "x"}, data)["verdict"] == "unmoved"
    assert scene.verdict_line(PLATE, "persuaded") == "* NYE IS PERSUADED."
    assert scene.verdict_line(PLATE, "none") == "* NYE IS UNMOVED.", "the seeded effect name printed as a word"
    assert scene.verdict_line(PLATE, "end") == "* NYE IS UNMOVED."


def test_the_fallback_rows_are_the_data_strings():
    data = scene.load(ROOT)
    answer = scene.fallback(data)
    assert answer["reply"] == [data["fallback_line_1"], data["fallback_line_2"]]
    assert answer["note"] == data["fallback_note"]
    assert answer["verdict"] == "unmoved"
    for row in answer["reply"]:
        assert scene.drawable(row), row
    assert data["voice_note"] == "NO VOICE CAME BACK."


def test_the_scene_draws_the_note_and_the_listening_state():
    draw = gml_function(read(PERSONA_GML), "pp_talk_scene_draw")
    assert "live_note" in draw, "the fallback note is set and never drawn"
    entry = gml_function(read(PERSONA_GML), "pp_talk_scene_draw_entry")
    assert 'live_stage == "listen"' in entry, "holding the voice key draws nothing in a cutscene"
    assert 'live_stage == "wait"' in entry, "a scene that is waiting looks frozen"
    assert "hint_wait" in entry


# ----------------------------------------------------------------------------- 6. the boundary contract


def test_the_clerk_widens_the_effects_and_everyone_else_is_unchanged(personas):
    judge = ai_bridge.Judge(os.path.join(ROOT, "data", "talk", "sailor_judge.json"), ROOT)
    assert personas[CLERK]["effects"] == ["none", "nudge", "soften", "setback"]
    assert personas[CLERK].get("bake") is False, "the bake report would be asked for fifteen rows it cannot have"
    payload = {"persona": CLERK, "player_text": "percy sent me", "turn": 1, "mood": "guarded", "history": []}
    task = ai_bridge.build_task(judge, ai_bridge.load_cards(ROOT), ai_bridge.load_encounters(ROOT),
                                payload, personas=ai_bridge.load_personas(ROOT))
    assert set(task["allowed"]) == {"none", "nudge", "soften", "setback"}, task.get("allowed")
    assert "soften" in task["allowed"], "a scene verdict of persuaded is impossible with the persona default"


def test_a_card_without_the_field_keys_exactly_as_it_did():
    """The three S1 to S3 chats are already recorded against their cache keys. Widening the effects must not move a
    single one of them, so the extra field enters the key only when the card declares it."""
    source = read(os.path.join(ROOT, "tools", "ai_bridge.py"))
    body = source[source.index("def build_task("):]
    body = body[:body.index("\ndef ")]
    assert 'if persona is not None and persona.get("effects"):' in body
    assert 'key_doc["effects"] = list(allowed)' in body
    # And the declared list is intersected with the judge's own vocabulary, so a card cannot invent an effect.
    assert "judge.effects or str(effect) in judge.effects_npc" in body


def test_the_probe_will_not_send_the_players_words_off_this_machine():
    import talk_scene_probe as probe

    source = read(PROBE)
    assert "LOOPBACK" in source and "is not loopback" in source
    assert "127.0.0.1" in source
    # The probe starts a bridge it also stops: a manual test must not leave a server behind.
    assert "start_bridge(" in source and "stop_bridge(" in source
    assert "--offline" in source, "the probe has no path that proves the fallback without a socket"
    with pytest.raises(probe.ProbeError) as refused:
        probe.base_url("example.com", 80)
    assert refused.value.code == 3, "a remote host raised the wrong code, so a wrapper would read it as success"
    assert probe.base_url("127.0.0.1", 8791) == "http://127.0.0.1:8791"


def test_the_project_makes_two_network_calls_and_they_are_both_the_boxes():
    calls = []
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "game")):
        for name in files:
            if not name.endswith(".gml"):
                continue
            path = os.path.join(dirpath, name)
            text = read(path)
            for match in re.finditer(r"^\s*[^/]*\bhttp_request\(", text, re.M):
                calls.append((os.path.relpath(path, ROOT), match.group(0).strip()))
    assert len(calls) == 2, "the scene leg added a third network call: %r" % (calls,)
    assert all(path.replace("\\", "/").endswith("pp_talk_live.gml") for path, _line in calls), calls
