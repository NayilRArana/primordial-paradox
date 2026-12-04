"""R17: live talk for every talkable id, graded mercy, source label, server autostart.

Covers the acceptance in brief-r17.md without a network, a model or a game
window: the bridge is driven in-process with injected rungs, and the server
is exercised over loopback HTTP with the fallback rung only.
"""
import json
import os
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib import request as urlrequest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ai_bridge  # noqa: E402

CARDS = ai_bridge.load_cards()
PERSONAS = ai_bridge.load_personas()
ENCOUNTERS = ai_bridge.load_encounters()
JUDGE = ai_bridge.Judge()


def _fallback_only(cache_dir):
    cache = ai_bridge.Cache(str(cache_dir))
    talk = ai_bridge.TalkJudge(cache=cache, judge=JUDGE)
    talk._injected = [("cache", talk._rung_cache), ("fallback", talk._rung_fallback)]
    return talk


def test_every_card_answers_with_no_400_and_a_graded_verdict(tmp_path):
    talk = _fallback_only(tmp_path / "cache")
    assert len(CARDS) >= 40, "expected every talkable card, got %d" % len(CARDS)
    for card_id in sorted(CARDS):
        answer = talk.judge_talk({"npc": card_id, "player_text": "hello friend, how are you today"})
        assert answer["verdict"] in ("persuaded", "unmoved", "angered"), card_id
        assert answer["will_delta"] in (20, 5, 0, -10), (card_id, answer["will_delta"])
        assert answer["reply"], card_id
        assert answer["npc"] == card_id, card_id


def test_pompey_fan_answers_with_an_unknown_encounter_id(tmp_path):
    talk = _fallback_only(tmp_path / "cache")
    for payload in (
        {"npc": "ped_pompey_fan", "encounter_id": "ped_pompey_fan",
         "player_text": "play up pompey, chips and the ferry home"},
        {"npc": "ped_pompey_fan", "encounter_id": "walk_pompey_fan",
         "player_text": "play up pompey, chips and the ferry home"},
        {"npc": "ped_pompey_fan", "player_text": "play up pompey, chips and the ferry home"},
        {"npc": "walk_pompey_fan", "player_text": "play up pompey, chips and the ferry home"},
    ):
        answer = talk.judge_talk(payload)
        assert answer["npc"] == "ped_pompey_fan", payload
        assert answer["reply"], payload


def test_every_persona_answers(tmp_path):
    talk = _fallback_only(tmp_path / "cache")
    persona_ids = sorted({row["id"] for row in PERSONAS.values()})
    assert persona_ids, "no personas loaded"
    for persona_id in persona_ids:
        answer = talk.judge_talk({"persona": persona_id, "player_text": "hello there, how are you"})
        assert answer["reply"], persona_id


def test_unknown_npc_and_encounter_is_still_a_400(tmp_path):
    talk = _fallback_only(tmp_path / "cache")
    try:
        talk.judge_talk({"npc": "no_such_character", "encounter_id": "no_such_encounter",
                         "player_text": "hello"})
    except ai_bridge.BadRequest:
        return
    raise AssertionError("an unknown npc with an unknown encounter must be a BadRequest")


def test_the_character_block_carries_the_rubric_for_every_card():
    for card_id, card in CARDS.items():
        block = ai_bridge.character_block(card)
        assert block["judge"]["win_with"], card_id
        assert block["judge"]["annoy_with"], card_id
        assert "soften is a strong positive" in block["judge"]["mercy_scale"], card_id
        assert block["style_examples"]["warm"] or block["style_examples"]["neutral"], card_id
        # Live mode carries no keyword list to match on: keywords are context
        # for the model, and the model judges sense, relevance and fit.
        assert "sense, relevance and fit" in block["judge"]["how_to_judge"], card_id


def test_the_fallback_is_graded_not_exact_phrase(tmp_path):
    talk = _fallback_only(tmp_path / "cache")
    card = CARDS["ped_pompey_fan"]
    weak_line = "please tell me about chips and the ferry, friend"
    rude_line = "you stupid fool, shut up and die"
    generic_line = "the weather is odd today"
    softened = talk.judge_talk({"npc": "ped_pompey_fan", "player_text": weak_line})
    angered = talk.judge_talk({"npc": "ped_pompey_fan", "player_text": rude_line})
    neutral = talk.judge_talk({"npc": "ped_pompey_fan", "player_text": generic_line})
    assert softened["will_delta"] > 0, softened
    assert angered["will_delta"] < 0, angered
    assert neutral["will_delta"] == 0, neutral
    assert card["id"] == "ped_pompey_fan"


def test_live_is_the_default_mode_in_gml():
    config = (ROOT / "game/scripts/pp_config/pp_config.gml").read_text(errors="ignore")
    assert '#macro PP_TALK_LIVE_MODE "live"' in config
    assert '#macro PP_INTRO_WIPE_STEPS 16' in config, "the R15 wipe macro must be preserved"
    live_gml = (ROOT / "game/scripts/pp_talk_live/pp_talk_live.gml").read_text(errors="ignore")
    assert 'mode_default: "live"' in live_gml


def test_the_source_label_exists_in_the_gml():
    src = (ROOT / "game/scripts/pp_talk_live/pp_talk_live.gml").read_text(errors="ignore")
    for word in ("LIVE", "LOCAL", "RECORDED", "FALLBACK"):
        assert '"%s"' % word in src, word
    assert "pp_talk_live_source_label_for" in src
    assert "pp_talk_live_draw_source" in src
    assert 'case "meta": return "LIVE"' in src
    assert 'case "open-weights": return "LOCAL"' in src
    assert 'case "replay": return "RECORDED"' in src
    assert 'case "fallback": return "FALLBACK"' in src


def test_the_launch_scripts_start_the_server():
    run = (ROOT / "tools/run.ps1").read_text(errors="ignore")
    assert "ai_bridge.py" in run and "--serve" in run, "run.ps1 must start the talk server"
    demo = (ROOT / "tools/demo.ps1").read_text(errors="ignore")
    assert "ai_bridge.py" in demo and "--serve" in demo, "demo.ps1 must start the talk server"
    play = ROOT / "tools/play.ps1"
    assert play.is_file(), "tools/play.ps1 is new in R17"
    text = play.read_text(errors="ignore")
    assert "ai_bridge.py" in text and "--serve" in text, "play.ps1 must start the talk server"
    assert "output\\PrimordialParadox" in text or "output/PrimordialParadox" in text
    assert "PrimordialParadox.exe" in text


class _StubHearer:
    model = "stub"
    interpreter = "stub"
    _last_error = ""

    def transcribe(self, wav):
        return "", "stub", False, 1

    def stop(self):
        return None


def test_the_live_server_answers_pompey_over_http(tmp_path):
    talk = _fallback_only(tmp_path / "cache")
    server = ai_bridge.serve(talk, _StubHearer(), port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        body = json.dumps({"npc": "ped_pompey_fan", "encounter_id": "ped_pompey_fan",
                           "player_text": "play up pompey, chips and the ferry home"}).encode()
        request = urlrequest.Request("http://127.0.0.1:%d/talk" % port, data=body,
                                     headers={"Content-Type": "application/json"})
        with urlrequest.urlopen(request, timeout=10) as response:
            assert response.status == 200
            answer = json.loads(response.read().decode())
        assert answer["npc"] == "ped_pompey_fan"
        assert answer["verdict"] in ("persuaded", "unmoved", "angered")
        assert answer["reply"]
    finally:
        server.shutdown()
        server.server_close()
