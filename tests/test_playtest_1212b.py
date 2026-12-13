"""Playtest 2026-12-12 fixes B, C, D (static checks on the GML): intro meters hidden, audio focus, Percy ending autosave."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OW = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8-sig")
AU = (ROOT / "game/scripts/pp_audio/pp_audio.gml").read_text(encoding="utf-8-sig")
SV = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")


def test_b_meters_hidden_during_intro_scene():
    i = OW.index("pp_police_hud_draw(_world);")
    head = OW[i - 260:i]
    assert 'intro == true' in head and "pp_scene_running(_world.scene)" in head
    assert 'START (TAB) OR ESC: SKIP' in OW


def test_c_focus_pauses_everything_and_blocks_new_sounds():
    focus = AU[AU.index("function pp_audio_focus"):AU.index("function pp_audio_step")]
    assert "audio_pause_all()" in focus and "audio_resume_all()" in focus
    assert "pp_audio_focus(!window_has_focus())" in AU
    plays = [m.start() for m in re.finditer(r"audio_play_sound\(", AU)]
    code = [p for p in plays if not AU[AU.rfind("\n", 0, p):p].lstrip().startswith("//")]
    for p in code:
        window = AU[max(0, p - 2600):p + 260]
        assert "focus_paused" in window, AU[p - 60:p + 80]


def test_d_percy_ending_autosave_queued_and_written():
    assert 'pp_save_ending_queue("percy " + _result + " autosave")' in OW
    step = SV[SV.index("function pp_save_autosave_step"):]
    step = step[:step.index("pp_save_autosave_step", 10) if "pp_save_autosave_step" in step[10:] else 2500]
    assert "pp_save_write(_purpose, true, true)" in step
    assert "ending_save" in SV[SV.index("function pp_save_init"):SV.index("function pp_save_slot_file")]
    # the write path still repairs and logs rejects
    assert "pp_save_repair(_snapshot" in SV
