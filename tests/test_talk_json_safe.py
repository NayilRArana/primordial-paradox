"""Crash 2026-12-12 14:22: 'JSON parse error : unexpected end of data' in pp_talk_live_async. Static check that every
json_parse in the talk paths goes through pp_json_safe_parse, plus a Python mirror of its structural gate."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TALK = [os.path.join(ROOT, "game", "scripts", d, d + ".gml") for d in ("pp_talk_live", "pp_talk_persona")]


def _read(p):
    return open(p, encoding="utf-8").read()


def test_no_unguarded_json_parse_in_talk_paths():
    for p in TALK:
        for i, line in enumerate(_read(p).splitlines(), 1):
            if "json_parse(" in line and not line.strip().startswith("//"):
                assert "pp_json_safe_parse" in _read(TALK[0]) and "try {" in line and "_t)" in line, (p, i, line)
        assert "json_decode(" not in _read(p)
    # the only raw json_parse in talk paths is the one inside the safe wrapper
    raw = [l for p in TALK for l in _read(p).splitlines() if re.search(r"(?<!safe_)json_parse\(", l) and not l.strip().startswith("//")]
    assert len(raw) == 1 and "_parse_error" in raw[0]


def test_handlers_use_safe_parse_and_mark_bridge_down():
    for p in TALK:
        s = _read(p)
        if "_async(" in s:
            assert "pp_json_safe_parse(_body)" in s and "pp_talk_bridge_mark_down" in s
    assert "pp_talk_bridge_down" in _read(TALK[0])


def safe_parse(text):
    """Python mirror of pp_json_safe_parse."""
    if not isinstance(text, str):
        return None
    t = text.strip()
    if len(t) < 2 or not ((t[0] == "{" and t[-1] == "}") or (t[0] == "[" and t[-1] == "]")):
        return None
    depth, in_str, esc = 0, False, False
    for i, c in enumerate(t):
        if in_str:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': in_str = False
        elif c == '"': in_str = True
        elif c in "{[": depth += 1
        elif c in "}]":
            depth -= 1
            if depth < 0 or (depth == 0 and i < len(t) - 1): return None
    if in_str or depth: return None
    try:
        return json.loads(t)
    except Exception:
        return None


def test_mirror_rejects_bad_bodies():
    for bad in ["", "   ", None, "<html>", '{"a":', '{"a":"b', "{", "[1,2", "}{", "ok", '{"a":1}{"b":2}']:
        assert safe_parse(bad) is None
    assert safe_parse('{"will_delta": 1, "reply": "a } b \\" c"}') == {"will_delta": 1, "reply": 'a } b " c'}
    assert safe_parse(" [1,2] ") == [1, 2]
