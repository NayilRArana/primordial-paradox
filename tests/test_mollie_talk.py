"""Phase N item 1 (2026-12-13): Mollie's battle talk. Every option is a taunt, every reply answers the taunt just said (proved by the game's own
pool index rule at the mercy a talk can have), and every line fits its box."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_mollie_talk as mmt  # noqa: E402

DL = {r["id"]: r for r in json.loads((ROOT / "data/dialogue/all.json").read_text(encoding="utf-8"))["dialogue"]}
TC = json.loads((ROOT / "data/talk_cards.json").read_text(encoding="utf-8"))
CARD = [c for c in TC["cards"] if c["id"] == "mollie_dunn"][0]
POOL = CARD["pools"]["neutral"]
ANSWER_WORD = {t[0][0]: t[2] for t in mmt.TAUNTS}


def taunt_index(line):
    lines, slots, pool = mmt.build()
    return lines.index(line[2:]) if line[2:] in lines else None


def test_options_are_the_taunts_and_each_reply_answers_its_own_line_at_any_legal_mercy():
    lines, slots, pool = mmt.build()
    assert POOL == pool and len(POOL) == 5
    word_for = {lines[i]: mmt.TAUNTS[i][2] for i in range(5)}
    for set_id in mmt.SETS:
        opts = DL[set_id]["lines"]
        assert len(opts) == 3 and len(set(opts)) == 3, set_id
        for line in opts:
            for mercy in (0, 20, 40, 100):                      # the meter before a talk; every option moves it by 20
                idx = (mmt.phash(mmt.norm(line)) + mercy) % len(POOL)
                reply = POOL[idx].lower()
                assert word_for[line[2:]] in reply, (set_id, line, mercy, POOL[idx])


def test_the_three_requested_taunts_are_present():
    text = " ".join(" ".join(DL[s]["lines"]) for s in mmt.SETS).lower()
    assert "southampton" in text and "btec" in text and "graduate job" in text


def test_every_line_fits_its_box_and_uses_the_font():
    for set_id in mmt.SETS:
        for l in DL[set_id]["lines"]:
            assert len(l) <= 30 and len(l[2:]) <= 28, l                # label is the line without "* ", cut at 28
    for pool in CARD["pools"].values():
        for l in pool:
            assert 1 <= len(l) <= 60, l                              # the schema bound: two full 30 column rows
            mmt.check_text(l)
    for rid, ls in mmt.INTRO.items():
        assert all(len(x) <= 28 for x in DL[rid]["lines"]) and DL[rid]["lines"] == ls


def test_replies_are_sheepish_ashamed_or_angry_not_the_old_jokes():
    blob = " ".join(POOL).lower()
    assert "same bus" not in blob and "russell" not in blob and "stories" not in blob
