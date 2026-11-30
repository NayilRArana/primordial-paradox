"""FX2 2026-11-30: result board fit, Static Jab's own animation, the Sky Splitter unlock and the attack cues.

The font is 8 px glyphs, the board's text area is 224 px (28 columns) and 3 rows of 10 px fit above the bottom border;
the same numbers as pp_text_board_cols and pp_text_board_rows_max in game/scripts/pp_battle_text/pp_battle_text.gml.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = 28
ROWS = 3


def load(*parts):
    with open(os.path.join(ROOT, *parts), "r", encoding="utf-8") as fh:
        return json.load(fh)


def read(*parts):
    with open(os.path.join(ROOT, *parts), "r", encoding="utf-8") as fh:
        return fh.read()


def wrap(text, cols=COLS):
    """The greedy word wrap of pp_font_wrap: a word moves whole, an over long word is split."""
    rows, row = [], ""
    for word in text.split(" "):
        while len(word) > cols:
            if row:
                rows.append(row)
                row = ""
            rows.append(word[:cols])
            word = word[cols:]
        trial = word if not row else row + " " + word
        if len(trial) <= cols:
            row = trial
        else:
            rows.append(row)
            row = word
    rows.append(row)
    return rows


def pages(lines):
    out, page, used = [], [], 0
    for line in lines:
        r = len(wrap(line))
        if page and used + r > ROWS:
            out.append(page)
            page, used = [], 0
        page.append(line)
        used += r
    if page:
        out.append(page)
    return out or [[]]


def dialogue():
    out = {}
    for d in load("data", "dialogue", "all.json")["dialogue"]:
        if "lines" in d:
            out[d["id"]] = d["lines"]
        else:
            out[d["id"]] = [l for pg in d.get("pages", []) for l in (pg if isinstance(pg, list) else pg.get("lines", []))]
    return out


def result_strings():
    d = dialogue()
    enc = load("data", "encounters", "all.json")["encounters"]
    powers = load("data", "powers.json")["powers"]
    unlock = [p["unlock_line"] for p in powers if "unlock_line" in p][0]
    shop = load("data", "shop.json")
    gold = max([v for v in shop["gold_drops"].values() if isinstance(v, (int, float))] + [99])
    gold_line = "* Got %d gold." % gold
    rises = [d["corrupt_rise_%d" % t] for t in (1, 2, 3)]
    return enc, d, unlock, gold_line, rises


def test_every_result_line_wraps_into_the_board():
    enc, d, unlock, gold_line, rises = result_strings()
    for e in enc:
        for key in ("win_dialogue_kill", "win_dialogue_spare", "lose_dialogue"):
            for line in d[e[key]]:
                assert len(wrap(line)) <= ROWS, (e["id"], line)
                assert all(len(w) <= COLS for w in line.split(" ")), (e["id"], line)
    for line in [unlock, gold_line] + [l for r in rises for l in r]:
        assert len(wrap(line)) <= ROWS, line


def test_longest_tier_combination_pages_fit():
    enc, d, unlock, gold_line, rises = result_strings()
    worst = 0
    for e in enc:
        for rise in rises:
            lines = list(d[e["win_dialogue_kill"]]) + [unlock] + list(rise) + [gold_line]
            ps = pages(lines)
            worst = max(worst, len(ps))
            for p in ps:
                assert sum(len(wrap(l)) for l in p) <= ROWS, (e["id"], p)
            # nothing lost or reordered by the split
            assert [l for p in ps for l in p] == lines
    assert worst >= 1


def test_paging_is_wired_in_gml():
    text = read("game", "scripts", "pp_battle_text", "pp_battle_text.gml")
    assert "function pp_text_board_pages" in text and "function pp_text_board_rows_max() { return 3; }" in text
    director = read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    assert "pp_text_board_pages(_lines)" in director
    assert "msg_pages" in director and 'pp_pressed("confirm")' in director


def test_static_jab_has_its_own_small_animation():
    powers = {p["id"]: p for p in load("data", "powers.json")["powers"]}
    assert powers["static_jab"]["anim"] == "spark_small"
    assert powers["sky_splitter"]["anim"] == "bolt_sky"
    director = read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    assert 'case "spark_small":' in director and 'case "bolt_sky":' in director
    assert 'if (_anim == "spark_small") return 24;' in director


def test_power_and_pattern_cues_exist_and_are_wired():
    powers = {p["id"]: p for p in load("data", "powers.json")["powers"]}
    want = {"static_jab": "zap", "sky_splitter": "thunder_crack", "tide_step": "splash",
            "entropy": "entropy", "gem_quake": "rumble"}
    cues = read("game", "scripts", "pp_audio", "pp_audio.gml")
    sync = read("tools", "sync_art.py")
    sfx = load("game", "datafiles", "sfx", "sfx.json") if os.path.exists(os.path.join(ROOT, "game", "datafiles", "sfx", "sfx.json")) else None
    director = read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    for pid, cue in want.items():
        assert powers[pid]["sfx"] == cue
    allcues = list(want.values()) + ["trident_thrust", "tidal_whoosh", "whirlpool_swirl", "finale_crash", "knife_slash"]
    for cue in allcues:
        assert '"%s"' % cue in cues, cue
        assert '"%s"' % cue in sync, cue
        assert os.path.exists(os.path.join(ROOT, "assets", "audio", "sfx", cue + ".wav")), cue
    assert sfx is None or sfx
    assert "pp_audio_play(string(_power.sfx))" in director
    for cue in ("trident_thrust", "tidal_whoosh", "whirlpool_swirl", "finale_crash"):
        assert '"%s"' % cue in director, cue


# ---- The Sky Splitter unlock, a port of pp_all_encounters_killed / pp_all_encounters_killed_latch -------------------

def counts(e):
    return not e.get("forced_defeat") and not e.get("unlock_exempt")


class Ledger:
    def __init__(self):
        self.flags = {}
        self.kills = 0
        self.spares = 0


def all_killed(ledger, encs):
    if ledger.spares > 0:
        return False
    counted = missing = flagged = 0
    for e in encs:
        has = ledger.flags.get("kill_" + e["id"], False)
        if not counts(e):
            continue
        flagged += 1 if has else 0
        counted += 1
        missing += 0 if has else 1
    if counted <= 0:
        return False
    return missing == 0  # GATE FIX 2026-11-30: flags only, the kill counter never credits a missing flag


def kill(ledger, encs, enc_id):
    """pp_battle_record on a kill: counter, flag, latch."""
    ledger.kills += 1
    ledger.flags["kill_" + enc_id] = True
    if ledger.flags.get("all_encounters_killed"):
        return False
    if all_killed(ledger, encs):
        ledger.flags["all_encounters_killed"] = True
        return True
    return False


def reachable_ids():
    maps = load("data", "maps", "all.json")
    found = set()

    def walk(o):
        if isinstance(o, dict):
            if o.get("kind") in ("battle", "marker") and isinstance(o.get("id"), str):
                found.add(o["id"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(maps)
    scenes = json.dumps(load("data", "scenes", "all.json"))
    found.update(re.findall(r'"cmd": "battle",\s*"id": "([a-z_0-9]+)"', scenes))
    return found


def test_every_counted_encounter_is_reachable_on_the_maps():
    encs = load("data", "encounters", "all.json")["encounters"]
    reach = reachable_ids()
    for e in encs:
        if counts(e):
            assert e["id"] in reach, "%s counts for the unlock but is on no map or scene" % e["id"]


def test_unlock_fires_once_when_the_last_counted_kill_lands():
    encs = load("data", "encounters", "all.json")["encounters"]
    ids = [e["id"] for e in encs if counts(e)]
    assert len(ids) >= 6 and "deck_hound" not in ids
    ledger = Ledger()
    fired = []
    for i in ids:
        fired.append(kill(ledger, encs, i))
    assert fired.count(True) == 1 and fired[-1] is True
    assert kill(ledger, encs, "percy") is False       # Percy never counts and never re-fires
    assert kill(ledger, encs, ids[0]) is False        # a repeat kill never re-fires


def test_a_spare_blocks_the_unlock():
    encs = load("data", "encounters", "all.json")["encounters"]
    ledger = Ledger()
    ledger.spares = 1
    assert not any(kill(ledger, encs, e["id"]) for e in encs if counts(e))


def test_old_save_without_kill_flags_is_NOT_credited_from_the_kill_counter():
    encs = load("data", "encounters", "all.json")["encounters"]
    ids = [e["id"] for e in encs if counts(e)]
    ledger = Ledger()
    ledger.kills = len(ids) - 1          # every kill but one made before the per-encounter flags existed
    assert not all_killed(ledger, encs)
    assert kill(ledger, encs, ids[0]) is False  # counter beyond the flags credits nothing; the other flags are still missing
    ledger.kills = 99
    assert not all_killed(ledger, encs)


def test_kill_flags_are_savable():
    flags = set(load("data", "flags.json")["flags"])
    for e in load("data", "encounters", "all.json")["encounters"]:
        if counts(e):
            assert "kill_" + e["id"] in flags, e["id"]
