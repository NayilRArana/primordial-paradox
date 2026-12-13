"""PLAYTEST BATCH 2026-12-13 Phase D: Mollie Dunn, the Solent student NPC, from knowledge/solent-npc-jokes.md."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
DL = {r["id"]: r for r in load("data/dialogue/all.json")["dialogue"]}
QUAY = [m for m in load("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay"][0]
SRC = (ROOT / "knowledge/solent-npc-jokes.md").read_text(encoding="utf-8")
CHAIN = sorted(i for i in DL if re.fullmatch(r"quay_mollie_\d[ab]", i))

def words(rows):
    return " ".join(l[2:] for r in rows for pg in r["pages"] for l in pg["lines"]).split()

def test_every_page_fits_the_box():
    for i in CHAIN + ["quay_mollie_again", "quay_mollie_calm"]:
        for pg in DL[i]["pages"]:
            assert 1 <= len(pg["lines"]) <= 3 and all(len(l) <= 28 and l.startswith("* ") for l in pg["lines"]), i
        assert len(DL[i]["pages"]) <= 3

def test_wording_is_the_file_word_for_word():
    sec = SRC.split("## Dialogue pages")[1].split("## Second visit")[0].split("\n", 1)[1]
    want = " ".join(" ".join(l.strip() for l in b.split("\n")[1:] if l.strip()) for b in re.split(r"\n(?=\d+\.\n)", sec.strip())).split()
    got = words([DL[i] for i in CHAIN])
    assert got[len("Mollie Dunn. Solent lanyard, soaked bomber jacket, one leaking umbrella.".split()):] == want
    assert words([DL["quay_mollie_again"]]) == "Back again? The sigh is free today.".split()
    assert words([DL["quay_mollie_calm"]]) == "Rain stopped. Ask me which uni.".split()
    assert "Russell Group" in " ".join(words([DL[i] for i in CHAIN])) and "\u2014" not in json.dumps(DL[CHAIN[0]], ensure_ascii=False)

def test_visits_hop_once_and_set_their_flag():
    # the engine ends a beat at a goto target (test_dialogue_v2), so a visit is entry a (3 pages, GO ON) then entry b
    flags = load("data/flags.json")["flags"]
    for v in (1, 2, 3):
        a, b = DL["quay_mollie_%da" % v], DL.get("quay_mollie_%db" % v)
        assert "mollie_%d" % v in flags
        assert a["choices"][0]["goto"] == "quay_mollie_%db" % v and "choices" not in b
        assert "mollie_%d" % v in a["choices"][0]["sets"] and "mollie_%d" % v in a["choices"][1]["sets"] and b["sets"] == ["mollie_%d" % v]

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
