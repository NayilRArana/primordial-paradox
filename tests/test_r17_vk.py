"""R17: no undefined vk_ constant in any GML, and the punctuation map uses numeric codes.

The coordinator replaced vk_period, vk_comma and friends with numeric Windows
codes in pp_input.gml because those names do not exist in GameMaker and crash
a build at compile time. This test fails on ANY vk_ name outside the known
good set, so a reintroduced vk_period fails here before a build does.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"

KNOWN_GOOD_VK = {
    "vk_anykey",
    "vk_backspace",
    "vk_down",
    "vk_enter",
    "vk_escape",
    "vk_f1",
    "vk_f2",
    "vk_f3",
    "vk_f5",
    "vk_f6",
    "vk_left",
    "vk_right",
    "vk_shift",
    "vk_space",
    "vk_tab",
    "vk_up",
}

# The old undefined names that caused the crash. None may appear in GML.
BAD_VK = {
    "vk_period",
    "vk_comma",
    "vk_semicolon",
    "vk_quote",
    "vk_slash",
    "vk_backslash",
    "vk_hyphen",
    "vk_equals",
    "vk_lbracket",
    "vk_rbracket",
    "vk_backquote",
}


def _gml_files():
    return sorted(GAME.rglob("*.gml"))


def test_no_undefined_vk_constant_in_any_gml():
    assert _gml_files(), "no GML files found under game/"
    bad = {}
    for path in _gml_files():
        text = path.read_text(errors="ignore")
        for match in re.finditer(r"\bvk_[a-zA-Z0-9_]+\b", text):
            name = match.group(0)
            if name not in KNOWN_GOOD_VK:
                bad.setdefault(name, []).append(str(path.relative_to(ROOT)))
    assert not bad, "undefined vk_ constants in GML: %s" % bad


def test_the_old_buggy_punctuation_names_are_gone():
    for path in _gml_files():
        text = path.read_text(errors="ignore")
        for name in sorted(BAD_VK):
            assert not re.search(r"\b%s\b" % name, text), "%s reappeared in %s" % (
                name, path.relative_to(ROOT))


def test_the_punctuation_map_uses_numeric_windows_codes():
    src = (GAME / "scripts/pp_input/pp_input.gml").read_text(errors="ignore")
    # 190 period, 188 comma, 186 semicolon, 222 quote, 191 slash, 220 backslash,
    # 189 hyphen, 187 equals, 219 lbracket, 221 rbracket, 192 backquote.
    expected = {
        190: ".",
        188: ",",
        186: ";",
        222: "'",
        191: "/",
        220: "\\",
        189: "-",
        187: "=",
        219: "[",
        221: "]",
        192: "`",
    }
    special = {220: '"\\\\"'}
    for code, char in expected.items():
        if code in special:
            assert "[%d, %s]" % (code, special[code]) in src, "numeric code %d missing" % code
            continue
        assert "[%d, \"%s\"]" % (code, char) in src, "numeric code %d for %r missing" % (code, char)
    # And the map is actually read with keyboard_check_pressed.
    assert "keyboard_check_pressed(_punct[_pi][0])" in src


def test_other_builtin_constant_families_are_known_good():
    # Audit for other undefined built-in names: every c_, gp_, mb_ and fa_
    # name in the GML must be a real GameMaker constant used by this repo.
    known = {
        "c_": {"c_black", "c_white"},
        "gp_": {
            "gp_axislh", "gp_axislv", "gp_face1", "gp_face2", "gp_face4",
            "gp_padd", "gp_padl", "gp_padr", "gp_padu",
            "gp_shoulderl", "gp_shoulderr", "gp_start",
        },
        "mb_": {"mb_any"},
        "fa_": {"fa_left"},
    }
    patterns = {
        "c_": r"\bc_[a-z]+\b",
        "gp_": r"\bgp_[a-z0-9_]+\b",
        "mb_": r"\bmb_[a-z_]+\b",
        "fa_": r"\bfa_[a-z_]+\b",
    }
    for family, pattern in patterns.items():
        found = set()
        for path in _gml_files():
            found.update(re.findall(pattern, path.read_text(errors="ignore")))
        extra = found - known[family]
        assert not extra, "%s names outside the known good set: %s" % (family, sorted(extra))
