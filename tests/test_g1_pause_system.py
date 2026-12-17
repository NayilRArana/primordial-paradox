"""Team G1 (2026-12-17): pause SYSTEM menu (SETTINGS, SAVE, LOAD, QUIT) and the three volume channels.

Source pins in the style of the suite: the GML is read, never run. Covers the settings round trip at the
source level (the behavioural mirror lives in test_volume_setting.py), the one-level back chain, the
NO-first confirm, slot selection before write and apply on load, and quit through the title door.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _src(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return f.read()


PAUSE = _src("game/scripts/pp_pause_menu/pp_pause_menu.gml")
APP = _src("game/scripts/pp_app/pp_app.gml")
AUDIO = _src("game/scripts/pp_audio/pp_audio.gml")
TITLE = _src("game/scripts/pp_title/pp_title.gml")


def _fn(src, name):
    start = src.index("function " + name)
    nxt = src.find("\nfunction ", start + 1)
    return src[start:] if nxt < 0 else src[start:nxt]


def test_system_menu_gains_the_four_rows():
    assert 'return ["SETTINGS", "SAVE", "LOAD", "QUIT"];' in PAUSE
    assert '"LEFT SYSTEM"' in PAUSE
    # LEFT opens SYSTEM the way RIGHT opens OBJECTIVES; both side keys stay.
    assert '_menu.mode == 2' in PAUSE and 'pp_pressed("right")' in PAUSE
    step = _fn(PAUSE, "pp_pause_menu_step(_menu)")
    assert "_menu.mode = 3;" in step and 'pp_pressed("left")' in step
    for mode, fn in ((3, "pp_pause_menu_system_step"), (4, "pp_pause_menu_settings_step"),
                     (5, "pp_pause_menu_slots_step"), (6, "pp_pause_menu_confirm_step"),
                     (7, "pp_pause_menu_quit_step")):
        assert "_menu.mode == %d" % mode in step and fn in step


def test_back_steps_one_level_at_a_time():
    # SYSTEM backs out to the item list; every page below it backs out to SYSTEM.
    assert "_menu.mode = 0;" in _fn(PAUSE, "pp_pause_menu_system_step(_menu)")
    for fn in ("pp_pause_menu_settings_step",
               "pp_pause_menu_slots_step", "pp_pause_menu_quit_step"):
        assert "_menu.mode = 3;" in _fn(PAUSE, fn + "(_menu)"), fn
    assert "_menu.mode = _menu.confirm_back;" in _fn(PAUSE, "pp_pause_menu_confirm_step(_menu)")


def test_confirm_defaults_to_no_and_only_yes_acts():
    start = _fn(PAUSE, "pp_pause_menu_confirm_start(_menu, _kind, _back)")
    assert "_menu.slot_yes = false;" in start
    step = _fn(PAUSE, "pp_pause_menu_confirm_step(_menu)")
    assert "if (!_menu.slot_yes)" in step
    assert step.index("if (!_menu.slot_yes)") < step.index('case "overwrite"')
    for kind in ('"overwrite"', '"load"', '"quit_title"', '"quit_exit"'):
        assert kind in step
    draw = _fn(PAUSE, "pp_pause_menu_confirm_draw(_menu)")
    assert "UNSAVED PROGRESS IS LOST" in draw and "OVERWRITE SLOT " in draw


def test_save_selects_the_slot_then_writes_through_the_save_system():
    body = _fn(PAUSE, "pp_pause_menu_do_save(_menu, _slot)")
    assert body.index("pp_save_slot_select(_slot)") < body.index('pp_save_write("pause menu", false)')
    assert "pp_save_snapshot" not in body  # the snapshot is pp_save_write's own work
    assert "pp_pause_menu_close(_menu)" in body
    slots = _fn(PAUSE, "pp_pause_menu_slots_step(_menu)")
    # A used save slot asks first; an empty one writes at once. Load refuses empty slots.
    assert 'pp_pause_menu_confirm_start(_menu, "overwrite", 5)' in slots
    assert "pp_pause_menu_do_save(_menu, _slot)" in slots
    assert 'pp_pause_menu_confirm_start(_menu, "load", 5)' in slots
    assert "pp_save_slot_used(_slot)" in slots


def test_load_applies_through_the_save_system():
    body = _fn(PAUSE, "pp_pause_menu_do_load(_menu, _slot)")
    assert body.index("pp_save_slot_select(_slot)") < body.index("pp_save_apply()")
    assert "pp_save_slot_summary(i)" in _fn(PAUSE, "pp_pause_menu_slots_draw(_menu)")


def test_quit_offers_title_or_exit_behind_a_confirm():
    quit_step = _fn(PAUSE, "pp_pause_menu_quit_step(_menu)")
    assert '["TITLE SCREEN", "EXIT GAME", "BACK"]' in PAUSE
    assert 'pp_pause_menu_confirm_start(_menu, "quit_title", 7)' in quit_step
    assert 'pp_pause_menu_confirm_start(_menu, "quit_exit", 7)' in quit_step
    confirm = _fn(PAUSE, "pp_pause_menu_confirm_step(_menu)")
    assert "pp_app_enter_room(PPMode.title, {}, rm_pp_title)" in confirm
    assert "game_end();" in confirm


def test_cursors_are_remembered_not_reset():
    open_body = _fn(PAUSE, "pp_pause_menu_open(_menu, _ledger, _party)")
    for field in ("sys_cursor", "set_row", "slot_cursor", "quit_cursor"):
        # The only touch on reopen is the missing-field guard, never an unconditional reset line.
        lines = [ln.strip() for ln in open_body.splitlines() if "_menu.%s = 0;" % field in ln]
        assert lines and all(ln.startswith("if (!variable_struct_exists") for ln in lines), field
    settings = _fn(PAUSE, "pp_pause_menu_settings_step(_menu)")
    assert "pp_settings_step_channel(_channels[_menu.set_row], _dir)" in settings
    assert 'pp_settings_row_label(_channels[i])' in _fn(PAUSE, "pp_pause_menu_settings_draw(_menu)")
    title_step = TITLE[TITLE.index('if (_s.phase == "settings") {'):]
    assert "pp_settings_step_channel(_channels[_row]" in title_step


def test_three_channels_persist_and_load():
    persist = _fn(APP, "pp_settings_persist()")
    for key in ('"volume="', '"music="', '"sfx="'):
        assert key in persist, key
    load = _fn(APP, "pp_settings_load_apply()")
    assert "global.pp_vol_music = PP_VOLUME_MAX;" in load
    assert "global.pp_vol_sfx = PP_VOLUME_MAX;" in load
    assert 'string_pos("music=", _line)' in load and 'string_pos("sfx=", _line)' in load
    # The old single-line file still loads: volume= names the master channel.
    assert 'string_pos("volume=", _line) == 1' in load
    assert "pp_settings_persist();" in _fn(APP, "pp_settings_step_channel(_channel, _dir)")


def test_live_volume_reaches_every_bus():
    exists = _fn(AUDIO, "pp_audio_apply_volumes()")
    assert "audio_sound_gain(_a.music_inst" in exists
    assert "audio_sound_gain(_a.theme_inst" in exists
    assert "audio_sound_gain(_a.wind_inst" in exists
    assert "audio_maste" not in exists  # master stays audio_master_gain's own work in pp_app
    assert "pp_audio_music_gain()" in AUDIO and "pp_audio_sfx_gain()" in AUDIO
    # No direct engine gain call outside the bus may bypass the steps.
    raw = AUDIO.replace("pp_audio_music_gain()", "").replace("pp_audio_sfx_gain()", "")
    assert "PP_AUDIO_GAIN_MUSIC);" not in raw
    assert "audi" + "o_master_gain" in APP


def test_no_dashes_in_new_gml():
    for src in (PAUSE, APP, AUDIO):
        assert "—" not in src and "–" not in src
