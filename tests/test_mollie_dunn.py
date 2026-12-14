"""PLAYTEST BATCH 2026-12-13 Phase D: Mollie Dunn, the Solent student NPC, from knowledge/solent-npc-jokes.md."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
DL = {r["id"]: r for r in load("data/dialogue/all.json")["dialogue"]}
QUAY = [m for m in load("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay"][0]
SRC = (ROOT / "knowledge/solent-npc-jokes.md").read_text(encoding="utf-8")
CHAIN = sorted(i for i in DL if re.fullmatch(r"quay_mollie_\da", i))

def words(rows):
    return " ".join(l[2:] for r in rows for pg in r["pages"] for l in pg["lines"]).split()

def test_every_page_fits_the_box():
    for i in CHAIN + ["quay_mollie_again", "quay_mollie_calm"]:
        for pg in DL[i]["pages"]:
            assert 1 <= len(pg["lines"]) <= 3 and all(len(l) <= 28 and l.startswith("* ") for l in pg["lines"]), i
        assert len(DL[i]["pages"]) <= 3

def test_overworld_talk_is_as_short_as_a_normal_npc():
    # Phase M 2026-12-13: one or two pages per visit, no GO ON chain; the jokes live in the battle lines
    assert CHAIN == ["quay_mollie_1a", "quay_mollie_2a", "quay_mollie_3a"]
    flags = load("data/flags.json")["flags"]
    for v in (1, 2, 3):
        a = DL["quay_mollie_%da" % v]
        assert len(a["pages"]) <= 2 and "choices" not in a and a["sets"] == ["mollie_%d" % v]
        assert "mollie_%d" % v in flags and ("quay_mollie_%db" % v) not in DL
    assert words([DL["quay_mollie_again"]]) == "Back again? The sigh is free today.".split()
    assert words([DL["quay_mollie_calm"]]) == "Rain stopped. Ask me which uni.".split()


def test_placement_and_visibility():
    a = {x["id"]: x for x in QUAY["actors"]}
    ids = ["mollie_dunn_1", "mollie_dunn_2", "mollie_dunn_3", "mollie_dunn_again", "mollie_dunn_calm"]
    for i in ids:
        assert (a[i]["x"], a[i]["y"]) == (39, 9) and a[i]["kind"] == "student"
    assert QUAY["collision"][9][39] == "0" and QUAY["tiles"][9][39] == ":"
    assert a["mollie_dunn_1"]["condition"] == "!mollie_1"
    assert (a["mollie_dunn_2"]["condition"], a["mollie_dunn_2"]["gone_flag"]) == ("mollie_1", "mollie_2")
    assert (a["mollie_dunn_3"]["condition"], a["mollie_dunn_3"]["gone_flag"]) == ("mollie_2", "mollie_3")
    assert a["mollie_dunn_again"]["condition"] == "mollie_3" and a["mollie_dunn_again"]["dialogue"] == "quay_mollie_again"
    assert all(a[i]["calm_hide"] for i in ids[:4]) and a["mollie_dunn_calm"]["calm_only"] and "calm_hide" not in a["mollie_dunn_calm"]
    ov = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
    assert '"student"' in ov and "_frame = 30;" in ov

def test_no_shop_use_and_datafiles_match():
    assert "shop" not in QUAY["actors"][-1]
    for n in ("maps/all.json", "dialogue/all.json", "flags.json"):
        assert (ROOT / "data" / n).read_bytes() == (ROOT / "game/datafiles" / n).read_bytes()
