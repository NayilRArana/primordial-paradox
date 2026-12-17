"""Card VOLUME-1: main menu master volume. Mirror of the clamp, step, persist and default rules, plus source pins."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = 10


def _src(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return f.read()


APP = _src("game/scripts/pp_app/pp_app.gml")
TITLE = _src("game/scripts/pp_title/pp_title.gml")


def clamp(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return MAX
    return max(0, min(MAX, int(round(v))))


def step(vol, d):
    return clamp(vol + d)


def load(text):
    """Mirror of pp_settings_load_apply: volume=/music=/sfx= lines, full volume per unnamed channel."""
    out = {"master": MAX, "music": MAX, "sfx": MAX}
    if text is None:
        return out["master"]
    for line in text.splitlines():
        line = line.strip().lower()
        digits = "".join(c for c in line if c.isdigit())
        if not digits:
            continue
        if line.startswith("volume=") or line.startswith("master="):
            out["master"] = clamp(int(digits))
        elif line.startswith("music="):
            out["music"] = clamp(int(digits))
        elif line.startswith("sfx="):
            out["sfx"] = clamp(int(digits))
    return out


def load_all(text):
    if text is None:
        return {"master": MAX, "music": MAX, "sfx": MAX}
    return load(text)


def test_default_is_full_volume():
    full = {"master": MAX, "music": MAX, "sfx": MAX}
    assert load_all(None) == full and load_all("") == full and load_all("junk") == full
    assert load_all("volume=") == full and load(None) == MAX


def test_clamp_and_steps_reach_zero_and_stop():
    assert clamp(-3) == 0 and clamp(99) == MAX and clamp("x") == MAX
    v = MAX
    for _ in range(25):
        v = step(v, -1)
    assert v == 0
    assert step(0, -1) == 0 and step(MAX, 1) == MAX


def test_persist_round_trip(tmp_path):
    p = tmp_path / "pp_settings.txt"
    for want in range(MAX + 1):
        p.write_text("volume=%d\nmusic=%d\nsfx=%d" % (want, MAX - want, want))
        got = load_all(p.read_text())
        assert got == {"master": want, "music": MAX - want, "sfx": want}
    # An old file with only the master key still loads, the other channels full.
    p.write_text("volume=7")
    assert load_all(p.read_text()) == {"master": 7, "music": MAX, "sfx": MAX}
    assert load_all("volume=99\nmusic=99") == {"master": MAX, "music": MAX, "sfx": MAX}


def test_gml_pins_clamp_default_and_file():
    assert "#macro PP_VOLUME_MAX 10" in APP
    assert 'function pp_settings_clamp(_v)' in APP and "clamp(round(_v), 0, PP_VOLUME_MAX)" in APP
    assert "global.pp_volume = PP_VOLUME_MAX;" in APP
    assert 'pp_save_area_path(PP_SETTINGS_FILE)' in APP and '"pp_settings.txt"' in APP
    assert "pp_save" not in re.sub(r"pp_save_area_path", "", APP[APP.index("function pp_settings_clamp"):APP.index("function pp_app_boot")])


def test_gain_applied_on_change_and_on_load():
    body = APP[APP.index("function pp_settings_apply"):APP.index("function pp_settings_load_apply")]
    assert "audio_master_gain(pp_settings_clamp(global.pp_volume) / PP_VOLUME_MAX)" in body
    assert "pp_muted" in body  # a PP_MUTE run stays silent
    assert re.search(r"function pp_settings_load_apply[\s\S]*?pp_settings_apply\(\);", APP)
    assert re.search(r"function pp_settings_step_channel[\s\S]*?pp_settings_apply\(\);", APP)
    assert "function pp_settings_step_volume(_dir) {" in APP
    assert "pp_audio_apply_volumes();" in APP
    boot = APP[APP.index("function pp_app_boot"):]
    assert boot.index("global.pp_muted = pp_app_mute_from_env();") < boot.index("pp_settings_load_apply();") < boot.index("global.pp = {")


def test_main_menu_settings_page_has_the_entry():
    step_src = TITLE[TITLE.index('if (_s.phase == "settings") {'):]
    assert "pp_settings_step_channel(" in step_src
    assert '"master", "music", "sfx"' in step_src
    draw = TITLE[TITLE.index("function pp_title_draw_settings"):]
    assert "pp_settings_row_label(_channels[i])" in draw
    assert '"BACK"' in draw
    assert "SHORE LEAVE" not in TITLE
    assert "settings_row: 0," in TITLE


def test_no_dashes_in_new_strings():
    for t in (APP, TITLE):
        assert "\u2013" not in t and "\u2014" not in t
