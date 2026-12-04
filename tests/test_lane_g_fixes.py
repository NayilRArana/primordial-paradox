"""Lane G regression tests: every fixed REAL claim from REPORT-D2 / REPORT-F.

These are source and data tests in the repo's usual style: they read the GML
and data the game actually loads and assert the fixed shape, so a revert of
any fix below fails a test.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(rel):
    return (ROOT / rel).read_text(errors="ignore")


def data(rel):
    return json.loads((ROOT / rel).read_text())


def test_dock_office_exit_tile_is_walkable():
    for room in data("data/maps/all.json")["maps"]:
        if room["id"] == "quay_dock_office":
            assert room["collision"][14][6] == "0", "exit trigger tile must not be blocked"
            assert room["tiles"][14][6] == "D"
            return
    raise AssertionError("quay_dock_office missing")


def test_ship_sample_is_loaded_by_pp_data():
    # F3 re-verified FALSE: game/scripts/pp_data/pp_data.gml loads
    # data/maps/ship_sample.json separately (card ASSEMBLE), and
    # tests/test_ship_deck.py pins the ship_sample trigger id. No change made.
    src = gml("game/scripts/pp_data/pp_data.gml")
    assert 'pp_data_json("maps/ship_sample.json")' in src
    maps = {r["id"]: r for r in data("data/maps/all.json")["maps"]}
    assert any(t.get("id") == "ship_sample" for t in maps["ship_small"]["triggers"])


def test_battle_mode_guards_unknown_encounter():
    src = gml("game/scripts/pp_app/pp_app.gml")
    assert 'show_debug_message("PP: battle mode, unknown encounter or enemy "' in src
    assert "pp_app_request(PPMode.overworld, { resumed: true });" in src


def test_persona_mode_guards_unknown_persona():
    src = gml("game/scripts/pp_talk_persona/pp_talk_persona.gml")
    assert 'if (!pp_talk_persona_open(_state)) {' in src
    assert "_state.finished = true;" in src


def test_scene_battle_passes_real_encounter_id():
    src = gml("game/scripts/pp_scene/pp_scene.gml")
    assert "var _done_encounter = _world.battle_request;" in src
    assert 'pp_overworld_battle_finished(_world, _done_encounter, "spare", "");' in src


def test_save_apply_resets_heat_clock():
    src = gml("game/scripts/pp_save/pp_save.gml")
    assert "global.pp_heat = { kills: pp_ledger_civilian_kills(_ledger), calm: 0 };" in src


def test_police_type_for_guards_missing_config():
    src = gml("game/scripts/pp_police/pp_police.gml")
    assert "if (is_undefined(_c)) return undefined;" in src
    assert "if (is_undefined(_t)) continue;" in src


def test_text_trailing_wait_completes():
    src = gml("game/scripts/pp_text/pp_text.gml")
    assert "_rv.wait == 0 && _rv.revealed >= pp_text_unit_length(_rv)" in src


def test_slice_defeat_checked_after_seen():
    src = gml("game/scripts/pp_app/pp_app.gml")
    assert "if (!_app.slice_seen) return true;" in src
    assert "_app.slice_lose = true;" in src


def test_audio_music_release_after_file_check():
    src = gml("game/scripts/pp_audio/pp_audio.gml")
    assert src.index("pp_audio_theme_release(_a, _fade_ms);") > src.index('if (_file == "")')
    assert "if (_a.music_inst > -1) pp_audio_music_stop();" in src
    assert "if (_stream < 0) continue;" in src


def test_dialogue_closed_check_before_draw():
    src = gml("game/scripts/pp_dialogue/pp_dialogue.gml")
    head = src[src.index("function pp_dialogue_draw"):src.index("function pp_dialogue_draw") + 400]
    assert "_d.closed" in head


def test_aim_computed_after_spawn_fit():
    src = gml("game/scripts/pp_dodge_recipe/pp_dodge_recipe.gml")
    seg = src[src.index("_pt = pp_arena_fit_spawn"):]
    assert seg.index("pp_arena_fit_spawn") < seg.index("point_direction")


def test_font_clip_dot_reachable():
    src = gml("game/scripts/pp_font/pp_font.gml")
    assert "PP_FRAME_W - _cx >= 8" not in src


def test_input_punctuation_mapped():
    src = gml("game/scripts/pp_input/pp_input.gml")
    # R17: the old vk_period and vk_comma names do not exist in GameMaker and
    # crash the build, so the map uses numeric Windows codes. 190 is period,
    # 188 is comma, 186 semicolon, 222 quote.
    assert "vk_period" not in src and "vk_comma" not in src
    assert '[190, "."]' in src and '[188, ","]' in src
    assert '[186, ";"]' in src and "[222, \"'\"]" in src
    assert "keyboard_check_pressed(_punct[_pi][0])" in src


def test_touch_disabled_resets_held():
    src = gml("game/scripts/pp_touch/pp_touch.gml")
    assert 'var _held0 = _t.held;' in src


def test_talk_live_matching_take_selection():
    src = gml("game/scripts/pp_talk_live/pp_talk_live.gml")
    assert "var _matches = [];" in src
    assert 'if (array_length(_matches) == 0) return "";' in src


def test_patterns_fixed():
    pats = {p["id"]: p for p in data("data/patterns/all.json")["patterns"]}
    assert all("sprite" in f for f in pats["police_aimed_volley"]["frames"])
    assert pats["percy_rain"]["frames"][0]["life"] == 60
    assert all(f["accel"] == 0.0 for f in pats["slime_splat"]["frames"])
    assert all(f["accel"] == 0.0 for f in pats["officer_stamp_grid"]["frames"])
    for pid in ("police_siren_sweep", "police_truncheon_sweep"):
        assert all(f.get("spread", 0) != 0 for f in pats[pid]["frames"] if f.get("count", 0) >= 2)


def test_narration_speakers_fixed():
    _d = data("data/dialogue/all.json")
    _rows = _d if isinstance(_d, list) else _d.get("dialogue", [])
    rows = {r["id"]: r for r in _rows}
    for rid in ("talk_rogue_wave", "talk_bilge_slime__k2", "talk_bilge_slime__k3"):
        assert rows[rid]["speaker"] == "narrator"
    assert rows["percy_phase2_line__k1"]["speaker"] == "percy"  # mixed row, quoted speech


def test_guards_present():
    assert 'variable_struct_exists(_world, "actors")' in gml("game/scripts/pp_storm/pp_storm.gml")
    assert 'variable_struct_exists(_cmd, "scene") ? _cmd.scene' in gml("game/scripts/pp_scene/pp_scene.gml")
    assert "if (!is_array(_state.live_history)) _state.live_history = [];" in gml("game/scripts/pp_talk_persona/pp_talk_persona.gml")
    assert 'variable_struct_exists(_row, "target")' in gml("game/scripts/pp_shop/pp_shop.gml")
    assert "save could not be restored" in gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert "pp_text_fit(_text, _tiles - 2)" in gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert "shown_max: 56," in gml("game/scripts/pp_talk_live/pp_talk_live.gml")


def test_tool_fixes_present():
    assert "if os.path.dirname(args.out):" in gml("tools/bake_open_filter.py")
    assert "ensure_ascii=False" in gml("tools/gen_drum_patterns.py")
    assert "if not isinstance(document, dict):" in gml("tools/bake_meta.py")
    assert 'document.get("moods") is not None' in gml("tools/bake_meta.py")
    assert '"hview": height' in gml("tools/gen_project.py")
    assert 'pr["substances_enabled"] = True' in gml("tools/gen_substances.py")
    assert "_trigger.marker_kind" in gml("tools/apply_calm_world.py")
    assert "sidecar" in gml("tools/make_ship_interior.py")
    assert "wessex trigger append pattern not found" in gml("tools/make_wessex_court.py")
