"""Phase P item 3 (2026-12-13, Nayil): WILL does not refill between battles for Percy or Zander. It lives in ledger.members[id].will,
which the save already writes and reads (optional on load, so an older save starts full). Only a save star refills it."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BD = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8-sig")
SAVE = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")


def body(src, name):
    i = src.index("function " + name)
    return src[i:src.index("\n}\n", i)]


def test_a_fight_starts_from_the_recorded_will_and_commits_what_is_left():
    assert "will: pp_party_member_will(_ledger, _id, _c.will_max)" in body(BD, "pp_battle_member_make")
    commit = body(BD, "pp_battle_members_commit")
    assert "_st.will = clamp(_m.will, 0, _m.will_max)" in commit and "_st.will = _m.will_max" not in commit
    assert "_max" in body(BD, "pp_party_member_will") and "variable_struct_exists(_st, \"will\")" in body(BD, "pp_party_member_will")


def test_only_the_save_star_refills_will():
    heal = body(BD, "pp_party_heal_all")
    assert "_st.will = _rows[i].will_max" in heal
    refills = [m.group(0) for m in re.finditer(r"_st\.will = [^;]*will_max;", BD)]
    assert refills == ["_st.will = _rows[i].will_max;"], refills   # the save star is the only place a record is refilled


def mirror_fight(record, will_spent, will_max):
    """pp_party_member_will then the fight, then the commit."""
    start = max(0, min(will_max, record.get("will", will_max)))
    left = max(0, start - will_spent)
    record["will"] = left
    return start, left


def test_will_carries_over_for_zander_and_percy_and_old_saves_start_full():
    party = json.loads((ROOT / "data/characters/party.json").read_text(encoding="utf-8"))["characters"]
    for c in party:
        wmax = c["will_max"]
        rec = {}                                   # an older save: no will in the record
        start, left = mirror_fight(rec, 1, wmax)
        assert start == wmax and left == wmax - 1
        start2, left2 = mirror_fight(rec, 1, wmax)
        assert start2 == wmax - 1 and left2 == max(0, wmax - 2), "the second fight starts where the first ended"
        rec["will"] = 0
        assert mirror_fight(rec, 1, wmax) == (0, 0)


def test_the_save_carries_will_per_member_and_loads_it_back():
    assert "will: _will, will_max: _c.will_max" in SAVE           # write
    assert "will: _pr.will, will_max: _pr.will_max" in SAVE        # load into the ledger record
    assert "is_undefined(pp_save_number(_r.will, 0, _wmax))" in SAVE  # range checked, so a corrupt value is refused
