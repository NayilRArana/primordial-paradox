"""MERCY lane 2026-11-28: the offline talk judge data is complete, drawable and wired (GML mirror in Python)."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p): return json.load(open(os.path.join(R, p), encoding="utf8"))
DOC = load("data/talk_offline.json")
CARDS = {c["id"]: c for c in load("data/talk_cards.json")["cards"]}
ALPHA = re.compile(r"^[A-Z .,'?!]+$")

def judge(card, line):
    r = DOC["rules"]; d = r["delta"]
    words = re.sub(r"[^a-z0-9 ]", " ", line.lower().replace("'", "")).split()
    weak_kw = [k.lower() for t in card.get("weak_topics", []) for k in t["keywords"]]
    kind = hostile = weak = 0; seen = set()
    for i, w in enumerate(words):
        if w in seen: continue
        seen.add(w)
        neg = any(x in r["negators"] for x in words[max(0, i - 2):i])
        if w in r["hostile"]:
            if neg: kind += 1
            else: hostile += 1
        elif w in r["kind"] and not neg: kind += 1
        if any(k == w or (len(k) >= 4 and w.startswith(k)) for k in weak_kw): weak += 1
    joined = " " + " ".join(words) + " "
    weak += sum(1 for k in weak_kw if " " in k and " " + k + " " in joined)
    calm = any(" " + p + " " in joined for p in r["calm_phrases"])
    if hostile: return d["angry"]
    if weak >= 1 and (kind or calm or weak >= 2): return d["soften"]
    if weak >= 1: return d["nudge"]
    if kind or calm: return d["kind_only"]
    return 0

def test_reactions_cover_every_card_and_fit_the_font():
    for cid in list(CARDS) + ["default", "petty_officer"]:
        key = cid if cid in DOC["reactions"] else CARDS[cid]["enemy"]
        assert key in DOC["reactions"], cid
    for e, tiers in DOC["reactions"].items():
        assert set(tiers) == {"warm", "nudge", "flat", "angry"}, e
        for lines in tiers.values():
            assert lines
            for l in lines:
                assert ALPHA.match(l) and len(l) <= 28, (e, l)

def test_kind_relevant_lines_raise_mercy_and_insults_do_not():
    s = CARDS["navy_sailor"]
    assert judge(s, "You have been on watch all night. Get some sleep.") == 20
    assert judge(s, "Hello friend, I am sorry for the trouble") == 5
    assert judge(s, "You stupid fool") < 0
    assert judge(s, "I will not hurt you, friend") > 0
    assert judge(s, "asdf qwer") == 0
    assert judge(s, "watch watch watch watch") == 10   # stuffing earns one hit only

def test_the_gml_routes_the_miss_row_to_the_judge():
    g = open(os.path.join(R, "game/scripts/pp_talk_live/pp_talk_live.gml"), encoding="utf8").read()
    assert "pp_talk_live_offline_answer(_battle, _battle.live_text)" in g
    assert "talk_offline.json" in open(os.path.join(R, "game/PrimordialParadox.yyp"), encoding="utf8").read()
    assert os.path.exists(os.path.join(R, "game/datafiles/talk_offline.json"))


def _all_cards():
    cards = dict(CARDS)
    cards["petty_officer"] = CARDS["morgan"]
    return cards

def test_three_suggested_lines_reach_the_spare_threshold_for_every_enemy():
    for key, card in _all_cards().items():
        lines = DOC["suggestions"][key]
        assert len(lines) == 3, key
        total = sum(judge(card, l) for l in lines)
        assert total >= 60, (key, total)
        assert DOC["waiting"][key]

def test_pure_insults_never_win():
    for key, card in _all_cards().items():
        total = 0
        for _ in range(3):
            total = max(0, total + judge(card, "you stupid fool coward"))
        assert total == 0, key
