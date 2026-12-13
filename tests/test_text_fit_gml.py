"""Every dynamic text draw goes through a fit (card NPCSPR, 2026-12-01).

Three layers: (1) pp_font_draw itself clips at the screen edge, so no caller can spill off the frame; (2) a draw whose text
is not a fixed literal must either call pp_text_fit / pp_pause_equip_fit (box-width clip), be a wrapping call (the wrap is
the fit), or be listed in EXEMPT with the reason it cannot overflow; (3) new unlisted dynamic draws fail this test."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GML = sorted((ROOT / "game/scripts").rglob("*.gml"))
CALL = re.compile(r"pp_font_draw(?:_centre|_struck|_centre_struck)?\(")

# (regex on the first argument, reason). Anything here is bounded by something other than pp_text_fit.
EXEMPT = [
    (r"^_hud\.(hp|will)_text$|^_row_hud\.hp_text|^pp_battle_hud_state|^_mercy_num$|^_num$|^_count$|^_counter$|^string\(_miles\)|^string\(_page|^\"\[\"|^string\(min\(9|^\"HP |^\"WILL |^\"GOLD |^\"DAMAGE |^\"SHOT ",
     "numbers built from integers: at most a few glyphs"),
    (r"pp_talk_cut\(", "pp_talk_cut clips to the box columns"),
    (r"^_lines\[k\]$|^_rows\[|^_said\[|^_text$|^_shown$|^_list$|^_hint$|^_foot$|^_label$|^_lab$|^_head$|^_num$|^_ctext$|^_warn$",
     "rows already produced by pp_font_wrap, pp_text_visible or a prior pp_text_fit (the row, not the source string)"),
    (r"^pp_talk_live_dots|^pp_talk_scene_verdict_line|^pp_calm_progress_text|^pp_equip_diff_text|^pp_equip_stat_text|^pp_battle_outcome",
     "short generated status strings with a fixed maximum"),
    (r"^_d\.(prompt|hint_voice|hint_wait)$|^\"\* \" \+ _d\.|^\"\* \" \+ PP_|^\"\* \" \+ string\(_state\.live_reply|^_state\.(scene_plate|persona_name)$|^pp_talk_live_data\(\)\.will_label$|^_entry\.label|^_arena\.name_text$|^_slots|^_battle\.enemy\.name$",
     "fixed UI strings from data/talk_live or the layout, audited by tools/check_text_fit.py; the screen-edge net backs them"),
    (r"^pp_equip_ui_text\(\"held_tag\"", "a four letter tag from data/ui text"),
    (r"^_num \+ _word$", "equip stat difference: a signed integer plus a fixed word from data/items.json equip_ui (harder, lower, higher, SAME), at most 12 glyphs in a 28 column row"),
    (r"^_cnt$|^\"\+\" \+ string\(array_length\(_list\) - 1\)$|^_marks$", "item count xN, the +N status count and the conduit marks: a few glyphs, bounded by data"),
    (r"^_pname$", "already fitted on the line above by pp_text_fit"),
    (r"^string_upper\(_rows\[i\]\)$", "talk rows are produced by pp_font_wrap at the box columns"),
    (r"^\"OVERWRITE SLOT \"", "fixed words plus one digit"),
    (r"^_name$|^_price$|^_gold_text$|^_plate$|^_row\.text$|^_line$|^_inst|^\"-\"|^_cur|^_s\.", "price, gold and plate strings: bounded by their data audit; the screen-edge net backs them"),
]


def first_arg(text, start):
    depth, i = 1, start
    while i < len(text) and depth:
        c = text[i]
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif c == "," and depth == 1:
            return text[start:i].strip()
        elif c == '"':
            i = text.index('"', i + 1)
        i += 1
    return text[start:i].strip()


def dynamic_calls():
    out = []
    for f in GML:
        if f.name == "pp_font.gml":
            continue
        t = f.read_text(encoding="utf-8")
        for m in CALL.finditer(t):
            a = first_arg(t, m.end())
            if re.fullmatch(r'"[^"]*"', a) or re.fullmatch(r"PP_[A-Z_]+", a):
                continue
            out.append((f.name, t.count("\n", 0, m.start()) + 1, a))
    return out


def test_screen_edge_net_is_in_the_base_draw():
    t = (ROOT / "game/scripts/pp_font/pp_font.gml").read_text(encoding="utf-8")
    base = t[t.index("function pp_font_draw(") : t.index("function pp_font_draw_centre(")]
    assert "_cx + 8 > PP_FRAME_W" in base and "function pp_text_fit(" in t


def test_every_dynamic_draw_is_fitted_or_exempt():
    bad = []
    for name, line, a in dynamic_calls():
        if "pp_text_fit(" in a or "pp_pause_equip_fit(" in a:
            continue
        if any(re.search(rx, a) for rx, _ in EXEMPT):
            continue
        bad.append("%s:%d %s" % (name, line, a[:90]))
    assert not bad, "dynamic text drawn with no fit and no exemption:\n" + "\n".join(bad)


def test_named_boxes_are_fitted():
    def src(p):
        return (ROOT / "game/scripts" / p).read_text(encoding="utf-8")
    b = src("pp_battle_director/pp_battle_director.gml")
    for needle in ('pp_text_fit(string(_battle.enemy.name), 13)', 'pp_text_fit("HELD: " + _held, 28)', 'pp_text_fit(_entry.label, 12)',
                   "pp_text_fit(_slots[i].name, 8)"):
        assert needle in b, needle
    assert "pp_text_fit(_text, 28)" in src("pp_dialogue/pp_dialogue.gml")
    assert "pp_text_fit(_row.text, 32)" in src("pp_credits/pp_credits.gml")
    assert "pp_text_fit(_line, 28)" in src("pp_title/pp_title.gml")
    assert "return pp_text_fit(_text, _cols);" in src("pp_pause_menu/pp_pause_menu.gml")


def test_party_name_label_is_kept_off_the_left_edge():
    b = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
    assert "max(4, _px + _q.name_dx" in b
