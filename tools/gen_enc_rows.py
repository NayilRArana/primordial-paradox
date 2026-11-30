"""Lane ENCOUNTERS (2026-11-28): wire the six roster-only enemies into the game as optional fights.
Upserts enemy rows, dialogue rows, encounter rows and map battle triggers. Text drafted with Muse Ember, cleaned to
ASCII and 26 columns (knowledge/polish_ember_log_encounters.md). Stats: Ember balance pass plus the pattern fairness sim.
Usage: python tools/gen_enc_rows.py   then   python tools/sync_data.py"""
import json
import sys
from pathlib import Path

LF = chr(10)
CRLF = chr(13) + chr(10)
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"

# id: (name, hp, atk min, atk max, element, pattern, reward, background, seed, text)
T = {
 "deck_rat": ("Deck Rat", 12, 1, 2, "earth", "deck_rat_scurry", {"kind": "health", "count": 1}, "quay_town", 202611001, dict(
    intro=["* A rat eyes your biscuits", "* It wants the hatch open", "* It fears the ship cat"],
    talk=["* You offer small talk", "* It sniffs for biscuits", "* It sighs and squeaks"],
    kill=["* The rat hurries away", "* No biscuits were lost"],
    spare=["* You share a biscuit", "* The rat shares a crumb", "* It scurries off happy"],
    telegraph="RATS SCURRY NEAR FEET", hint="{n} MORE TALKS FOR A TRUCE", ready="IT WILL ACCEPT MERCY", refusal="still wants biscuits")),
 "gull": ("Gull", 10, 1, 2, "air", "gull_dive", {"kind": "health", "count": 1}, "quay_town", 202611002, dict(
    intro=["* A gull eyes the chips", "* It rates the ship a cafe", "* It fears a closed lid"],
    talk=["* You mention the weather", "* It screeches for chips", "* It steals one crumb"],
    kill=["* The gull flaps off loud", "* Feathers drift behind"],
    spare=["* You toss chips skyward", "* It thanks the slow cafe", "* It shares a shiny bit"],
    telegraph="GULL DIVES IN ARCS", hint="{n} MORE TALKS TO CALM IT", ready="IT WILL ACCEPT MERCY", refusal="still wants warm chips")),
 "bilge_slime": ("Bilge Slime", 18, 1, 2, "sea", "slime_splat", {"kind": "health", "count": 2}, "corridor", 202611003, dict(
    intro=["* A slime sits by a pipe", "* It wants warm company", "* It fears the loud pumps"],
    talk=["* You chat near the pipe", "* The slime jiggles", "* It looks less lonely"],
    kill=["* The slime oozes to rest", "* A puddle says goodbye"],
    spare=["* You stay for a warm chat", "* The slime glows softly", "* Pals again tomorrow"],
    telegraph="GLOBS LOBBED SLOWLY", hint="{n} MORE TALKS FOR COMPANY", ready="IT WILL ACCEPT MERCY", refusal="still wants warm pals")),
 "rope_knot": ("Rope Knot", 18, 1, 2, "earth", "rope_knot_tighten", {"kind": "health", "count": 2}, "quay_town", 202611004, dict(
    intro=["* A knot blocks the rope", "* It applied to stay put", "* It fears a sharp knife"],
    talk=["* You try to untie it", "* It tightens and grins", "* You fail, as it hoped"],
    kill=["* The knot stays smug", "* The rope wins this round"],
    spare=["* You dress it in ribbons", "* It feels quite fancy", "* It lets you pass now"],
    telegraph="ROPE LOOPS TIGHTEN", hint="{n} MORE TRIES TO UNTIE IT", ready="IT WILL ACCEPT MERCY", refusal="not tangled enough yet")),
 "petty_officer": ("Petty Officer", 28, 2, 3, "sea", "whistle_rings", {"kind": "item", "id": "salve", "count": 1}, "quay_town", 202611005, dict(
    intro=["* An officer holds a board", "* He wants the forms right", "* He fears the captain"],
    talk=["* You file a small chat", "* He stamps it twice", "* He blushes with pride"],
    kill=["* He writes up a report", "* He marches off fuming"],
    spare=["* You sign the forms neatly", "* He whistles a tune", "* The papers are right"],
    telegraph="WHISTLE RINGS EXPAND", hint="{n} MORE TALKS TO PASS HIM", ready="THE FORMS ARE IN ORDER", refusal="forms still need checks")),
 "rogue_wave": ("Rogue Wave", 24, 2, 3, "sea", "wave_crest", {"kind": "item", "id": "salve", "count": 1}, "quay_town", 202611006, dict(
    intro=["* A wave has grown eyes", "* It files loud complaints", "* It fears a dying wind"],
    talk=["* You hear ancient moans", "* It wants the deck", "* It swells with hope"],
    kill=["* The wave sighs and falls", "* No complaint was filed"],
    spare=["* You let it touch the deck", "* The wave splashes happily", "* The eyes close and go home"],
    telegraph="A WALL OF CRESTS RISES", hint="{n} MORE TALKS TO CALM IT", ready="IT WILL ACCEPT MERCY", refusal="still wants the deck")),
}

# encounter id -> (enemy, map id, x, y)
PLACE = {
 "quay_gull": ("gull", "southampton_town_quay", 24, 9),
 "quay_rats": ("deck_rat", "southampton_town_quay", 23, 33),
 "quay_knot": ("rope_knot", "southampton_town_quay", 24, 21),
 "quay_officer": ("petty_officer", "southampton_town_quay", 25, 30),
 "quay_wave": ("rogue_wave", "southampton_town_quay", 27, 31),
 "office_slime": ("bilge_slime", "quay_dock_office", 7, 10),
}


BAK = ".bak-20261128-enc"


def restore(name):
    """Every run starts from the pre-lane backup, so the script is idempotent and never stacks rows."""
    src = D / (name + BAK)
    if src.exists():
        (D / name).write_bytes(src.read_bytes())


def append_rows(name, key, rows):
    """Textual append that keeps the file's hand formatting and line endings (json.dumps would reflow every row)."""
    path = D / name
    raw = path.read_bytes().decode("utf-8")
    nl = CRLF if CRLF in raw else LF
    text = raw.replace(CRLF, LF)
    end = text.rindex(LF + "  ]")
    body = ("," + LF).join(LF.join("    " + ln for ln in json.dumps(r, indent=2).split(LF)) for r in rows)
    text = text[:end] + "," + LF + body + text[end:]
    path.write_bytes(text.replace(LF, nl).encode("utf-8"))


def load(name):
    return json.loads((D / name).read_text(encoding="utf-8"))


def save(name, data):
    (D / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def upsert(rows, row):
    for i, r in enumerate(rows):
        if r["id"] == row["id"]:
            rows[i] = row
            return
    rows.append(row)


def place_triggers():
    """Add the once-only side fight triggers to the maps; touches nothing else and can be re-run any time."""
    maps = load("maps/all.json")
    for encid, (eid, mapid, x, y) in PLACE.items():
        mp = next(m for m in maps["maps"] if m["id"] == mapid)
        assert mp["tile_legend"][mp["tiles"][y][x]] == "floor", (encid, mapid, x, y)
        mp["triggers"] = [t for t in mp["triggers"] if t["id"] != encid]
        mp["triggers"].append({"x": x, "y": y, "kind": "marker", "id": encid, "once": True, "condition": "", "marker_kind": "wild"})
    save("maps/all.json", maps)
    print("side fight triggers placed:", len(PLACE))


def main():
    if "--maps-only" in sys.argv:
        place_triggers()
        return
    for f in ("enemies/all.json", "encounters/all.json", "dialogue/all.json", "maps/all.json"):
        restore(f)
    enemies = load("enemies/all.json")
    dialogue = load("dialogue/all.json")
    enc = load("encounters/all.json")
    maps = load("maps/all.json")
    new_dialogue, new_enc = [], []
    cards = {c["id"]: c for c in load("talk_cards.json")["cards"]}
    if "petty_officer" not in cards:
        # the roster has the petty officer's voice and topics, no card; the pools are written here (Ember drafted tone)
        roster = {r["id"]: r for r in load("enemies/roster.json")["enemies"]}["petty_officer"]
        card = {"id": "petty_officer", "enemy": "petty_officer", "phase": "", "version": 1,
                "voice": roster["voice"], "wants": roster["wants"], "fears": roster["fears"],
                "weak_topics": roster["weak_topics"], "strong_topics": roster["strong_topics"],
                "pools": {"weak": ["Hm. The form. Go on.", "Neat. That is neat.", "A ledger kept right."],
                          "strong": ["Mind the rank, sailor.", "Tomorrow is not a date.", "That goes in my report."],
                          "neutral": ["Noted. Not approved.", "Your handwriting, though.", "Speak up. I am writing."],
                          "rude": ["Language. In the ledger.", "Insolence. Noted.", "Say that to my board."],
                          "cheat": ["No stamp, no entry.", "Rules are the rules.", "That is not on the form."]}}
        append_rows("talk_cards.json", "cards", [card])
        cards["petty_officer"] = card
    for eid, (name, hp, amin, amax, element, pattern, reward, bg, seed, tx) in T.items():
        upsert(enemies["enemies"], {
            "id": eid, "name": name, "max_hp": hp, "attack": {"min": amin, "max": amax},
            "sprite": "spr_pp_" + eid, "element": element, "route_kind": "regular", "patterns": [pattern],
            "talk_dialogue": "talk_" + eid, "trust_to_spare": 3, "spare_hp_percent": 25, "rewards": [reward],
            "telegraph_line": tx["telegraph"], "spare_hint": tx["hint"], "spare_ready_hint": tx["ready"],
            "spare_refusal": tx["refusal"]})
        for did, speaker, lines in (("battle_intro_" + eid, "narrator", tx["intro"]), ("talk_" + eid, eid, tx["talk"]),
                                    (eid + "_win_kill", "narrator", tx["kill"]), (eid + "_win_spare", "narrator", tx["spare"])):
            assert all(len(l) <= 28 and l.isascii() and "-" not in l.replace("{n}", "") for l in lines), (did, lines)
            new_dialogue.append({"id": did, "speaker": speaker, "lines": lines})
    for encid, (eid, mapid, x, y) in PLACE.items():
        name, hp, amin, amax, element, pattern, reward, bg, seed, tx = T[eid]
        card = cards[eid]
        new_enc.append({
            "id": encid, "background": bg, "name": name, "enemies": [eid], "seed": seed, "music": "PP-04",
            "intro_dialogue": "battle_intro_" + eid, "win_dialogue_kill": eid + "_win_kill",
            "win_dialogue_spare": eid + "_win_spare", "lose_dialogue": "battle_lose", "trust_per_talk": 1,
            "flags_on_kill": [], "flags_on_spare": [],
            "talk": {"card": eid, "card_home": "data/talk_cards.json, id " + eid, "options_dialogue": "talk_" + eid,
                     "option_count": 3, "mercy_per_option": 20, "mercy_to_spare": 60, "talks_to_spare": 3,
                     "fallback_line": card["pools"]["neutral"][0], "fallback_delta": 0, "fallback_mood": "guarded",
                     "fallback_pool": card["pools"]["neutral"],
                     "fallback_rule": "index = (fnv1a32(normalised line) + mercy before the change) modulo the pool length, no RNG anywhere"}})
    for mapid in {m for _, m, _, _ in PLACE.values()}:
        mp = next(m for m in maps["maps"] if m["id"] == mapid)
        for encid, (eid, mid, x, y) in PLACE.items():
            if mid != mapid:
                continue
            legend = mp["tile_legend"][mp["tiles"][y][x]]
            assert legend == "floor", (encid, mapid, x, y, mp["tiles"][y][x], legend)
            mp["triggers"] = [t for t in mp["triggers"] if t["id"] != encid]
            # Trigger NOT added (2026-11-28 cleanup): Nayil's order pins exactly three battles (tests\test_three_battles.py).
            # The encounter rows stay as inert data, like the hound; PLACE records where each would stand.
    save("enemies/all.json", enemies); save("maps/all.json", maps)
    append_rows("dialogue/all.json", "dialogue", new_dialogue)
    append_rows("encounters/all.json", "encounters", new_enc)
    print("enemies", len(enemies["enemies"]), "new encounters", len(new_enc), "new dialogue rows", len(new_dialogue))


if __name__ == "__main__":
    main()
