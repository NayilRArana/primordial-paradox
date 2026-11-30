"""PART 4 (2026-11-30): comic, fictional, non instructional 'substances' items, statuses and the Bloke By The Bins.
Muse Ember writes the copy (plain numbered list); this script cleans it and integrates it. Switch: data/project.json
substances_enabled. Usage: python -I tools/gen_substances.py --fetch ; python -I tools/gen_substances.py --apply"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gen_pedestrians import clean, parse, ask, D, CACHE, LOG, LF, CRLF, append_rows, STYLE  # noqa: E402

SUB_CACHE = ROOT / "knowledge" / "sub_ember_cache.json"
# id: (name, what the writer pictures); vague, fictional, no how to, no dosing, no real brands
ITEMS = {
 "fruity_disposable": ("Fruity Disposable", "a neon fruit flavoured disposable vape that smells like a sweet shop; you feel puffed up and a bit floaty"),
 "roll_up": ("Wonky Roll Up", "a thin hand rolled cigarette from a pouch; you wheeze and feel like a noir detective for a minute"),
 "suspicious_roll": ("Suspicious Roll", "a herbal smelling joke cigarette; everything is slow, snacks sound great, everything is mildly hilarious"),
 "snow_day_powder": ("Snow Day Powder", "a parody 'snow day' sachet of mystery white fizz; you move fast and jittery, then pay for it"),
 "technicolour_blotter": ("Technicolour Blotter", "a tiny novelty stamp of paper that makes the quay look like a screensaver; commands get muddled"),
 "mystery_mushrooms": ("Mystery Mushrooms", "mushrooms of unknown origin from the Common; the carpet breathes, the seagulls hold a meeting"),
 "nicotine_pouch": ("Mint Pouch", "a tiny mint pouch tucked in the cheek; a small steady buzz, a small steady wheeze"),
 "special_brew": ("Special Brew Can", "a huge cheap strong lager can the bloke calls 'the good stuff'"),
}
PROMPT = STYLE + (" Comic, fictional, parody, no instructions, no dosing, no brands. Item: {brief}. Reply ONLY a numbered list 1 to 4: "
 "1 an item description max 56 characters deadpan British voice (example: 'Found behind a radiator in halls. Still warm.'); "
 "2 use line one, 3 use line two, each max 26 characters, start with '* ' (example: '* You eat everything.'); "
 "4 a one word status badge flavour, a funny past tense verb phrase of 3 words max.")
DEALER_PROMPT = STYLE + (" Character: the Bloke By The Bins, a whispering lurker by the Southampton quay bins with a trench coat lined with oddities, "
 "sells comic fictional novelty items, never says what they really are, paranoid, oddly polite. Reply ONLY a numbered list 1 to 8: "
 "1 his funny nickname, 2 to 4 three whispered greeting lines for a box (each max 26 characters, start with '* '), "
 "5 shop counter line max 40 characters spoken by him, 6 his nickname again with title like 'Bargate Barry', 7 a darker but mild line about what he mutters when you leave max 26 chars starting '* ', 8 a 3 word shop name.")


def fetch():
    cache = json.loads(SUB_CACHE.read_text(encoding="utf-8")) if SUB_CACHE.exists() else {}
    jobs = [(k, PROMPT.format(brief=v[1])) for k, v in ITEMS.items() if k not in cache] + ([("dealer", DEALER_PROMPT)] if "dealer" not in cache else [])
    with LOG.open("a", encoding="utf-8", newline="\n") as log:
        for k, pr in jobs:
            reply = ask(pr)
            cache[k] = reply
            log.write("## Ember call substances:%s (2026-11-30)" % k + LF + LF + "Prompt: " + pr[:200] + LF + LF + "Reply:" + LF + reply + LF + LF)
    SUB_CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8", newline="\n")
    print("fetched", len(jobs))


def S(i, n, desc, dur, short, glyph, col, extra, ap, **k):
    r = {"id": i, "name": n, "description": desc, "duration_turns": dur, "stacking": "refresh", "tick_effect": "none", "tick_amount": 0}
    r.update(extra); r.update(k); r["applied_by"] = ap
    r["inflict_line"] = "* {target} is " + n + "."; r["expire_line"] = "* The " + n.lower() + " wears off."
    r["indicator"] = {"glyph": glyph, "colour": col}; r["short"] = short
    return r


STATUS = [
 S("puffed", "Puffed", "Cloud cover: the SOUL moves at 115 percent speed, but commands may swap.", 3, "PUFFED", "cup", "white", {"arena_move_multiplier_percent": 115, "command_swap_chance_percent": 10}, ["fruity_disposable", "mint_pouch"], self_only=True, hint_actor="You float, slightly."),
 S("wheezy", "Wheezy", "A noir cough: lose 1 HP at the end of every turn.", 3, "WHEEZE", "zzz", "grey", {}, ["roll_up"], tick_effect="hp_loss", tick_amount=1, tick_timing="end_of_turn", can_kill=False, tick_line="* {target} coughs, nobly.", self_only=True, hint_actor="You cough, with style."),
 S("mellow", "Mellow", "Slow and easily amused: SOUL at 60 percent speed, commands may swap, regain 1 HP a turn.", 3, "MELLOW", "leaf", "mercy_hi", {"arena_move_multiplier_percent": 60, "command_swap_chance_percent": 20}, ["suspicious_roll"], tick_effect="hp_gain", tick_amount=1, tick_timing="end_of_turn", tick_line="* {target} giggles at nothing.", self_only=True, hint_actor="Everything is mildly hilarious."),
 S("jittery", "Jittery", "Wired: act twice, then pay for it. Lose 2 HP at the end of every turn.", 2, "JITTER", "flake", "white", {"actions_per_turn": 2}, ["snow_day_powder"], tick_effect="hp_loss", tick_amount=2, tick_timing="end_of_turn", can_kill=False, tick_line="* {target} twitches, then dips.", self_only=True, hint_actor="Two rounds, then the crash."),
 S("tripping", "Technicolour", "The quay looks like a screensaver: commands swap 40 percent of the time, SOUL at 90 percent speed.", 3, "TECHNI", "eye", "will", {"command_swap_chance_percent": 40, "arena_move_multiplier_percent": 90}, ["technicolour_blotter"], self_only=True, hint_actor="The seagulls are in colour."),
 S("shroomed", "Shroomed", "The carpet breathes: commands swap 30 percent of the time, SOUL at 80 percent speed.", 3, "SHROOM", "leaf", "low_hi", {"command_swap_chance_percent": 30, "arena_move_multiplier_percent": 80}, ["mystery_mushrooms"], self_only=True, hint_actor="Chance of anything."),
]


def apply():
    cache = json.loads(SUB_CACHE.read_text(encoding="utf-8"))
    # statuses
    sp = D / "status_effects.json"
    st = json.loads(sp.read_text(encoding="utf-8"))
    st["status_effects"] = [r for r in st["status_effects"] if r["id"] not in {s["id"] for s in STATUS}] + STATUS
    for r in st["status_effects"]:
        if r["id"] in ("puffed",):
            r["applied_by"] = ["fruity_disposable", "nicotine_pouch"]
    nl = CRLF if CRLF in sp.read_bytes().decode("utf-8") else LF
    sp.write_bytes((json.dumps(st, indent=2) + LF).replace(LF, nl).encode("utf-8"))
    # items
    ip = D / "items.json"
    it = json.loads(ip.read_text(encoding="utf-8"))
    ids = set(ITEMS) | {"nicotine_pouch"}
    mech = {
     "fruity_disposable": dict(kind="heal", heal=3, also_inflicts="puffed", also_target="self", also_duration_turns=3),
     "roll_up": dict(kind="will_heal", will_heal=6, also_inflicts="wheezy", also_target="self", also_duration_turns=3),
     "suspicious_roll": dict(kind="heal", heal=5, also_inflicts="mellow", also_target="self", also_duration_turns=3),
     "snow_day_powder": dict(kind="inflict", inflicts="jittery", target="self", duration_turns=2),
     "technicolour_blotter": dict(kind="inflict", inflicts="tripping", target="self", duration_turns=3),
     "mystery_mushrooms": dict(kind="heal", heal=9, also_inflicts="shroomed", also_target="self", also_duration_turns=3),
     "nicotine_pouch": dict(kind="will_heal", will_heal=4, also_inflicts="puffed", also_target="self", also_duration_turns=2),
     "special_brew": dict(kind="inflict", inflicts="drunk", target="enemy", duration_turns=3),
    }
    ITEMS["nicotine_pouch"] = ITEMS.pop("nicotine_pouch")
    rows = []
    for k, (name, brief) in ITEMS.items():
        a = parse(cache[k])
        desc = clean(a.get(1) or "Bought from a bloke. Do not ask.", 56)
        ul = [clean(a.get(2) or "* You try it.", 26, star=True), clean(a.get(3) or "* Nobody judges.", 26, star=True)]
        if mech[k].get("inflicts") and mech[k].get("target") == "enemy":
            ul[1] = "* {enemy} is " + STATUS_NAME.get(mech[k]["inflicts"], "Drunk") + "."
        row = {"id": k, "kind": mech[k].pop("kind"), "name": name, "description": desc}
        row.update(mech[k]); row["max_carry"] = 3; row["use_lines"] = ul; row["substance"] = True
        rows.append(row)
    it["items"] = [x for x in it["items"] if x["id"] not in {r["id"] for r in rows}] + rows
    nl = CRLF if CRLF in ip.read_bytes().decode("utf-8") else LF
    ip.write_bytes((json.dumps(it, indent=2) + LF).replace(LF, nl).encode("utf-8"))
    # dealer shop and dialogue
    d = parse(cache["dealer"])
    nick = clean(d.get(6) or d.get(1) or "Bargate Barry", 24)
    shp = D / "shop.json"
    sh = json.loads(shp.read_text(encoding="utf-8"))
    price = {"fruity_disposable": 8, "roll_up": 5, "suspicious_roll": 9, "snow_day_powder": 12, "technicolour_blotter": 11, "mystery_mushrooms": 10, "nicotine_pouch": 6, "special_brew": 4}
    shop = {"id": "bloke_by_the_bins", "name": clean(d.get(8) or "Bins Corner Sundries", 30), "location": "", "npc_line": clean(d.get(5) or "Psst. Budge up. Nobody saw.", 40),
            "currency": "gold", "inventory": sorted([{"item": k, "price": v} for k, v in price.items()], key=lambda r: r["price"]), "not_sold": [],
            "not_sold_note": "Calm map only: the Bloke By The Bins stands on the quay after all_encounters_killed and only while project.json substances_enabled is true."}
    sh["shops"] = [s for s in sh["shops"] if s["id"] != shop["id"]] + [shop]
    nl = CRLF if CRLF in shp.read_bytes().decode("utf-8") else LF
    shp.write_bytes((json.dumps(sh, indent=2) + LF).replace(LF, nl).encode("utf-8"))
    dj = json.loads((D / "dialogue/all.json").read_text(encoding="utf-8"))["dialogue"]
    if not any(x["id"] == "quay_bloke_idle" for x in dj):
        lines = [clean(d.get(i) or "* He whispers, just a bit", 26, star=True) for i in (2, 3, 4)]
        append_rows("dialogue/all.json", [{"id": "quay_bloke_idle", "speaker": "narrator", "lines": lines},
                                          {"id": "quay_bloke_leave", "speaker": "narrator", "lines": [clean(d.get(7) or "* He mutters at the bins", 26, star=True)]}])
    # switch
    pj = D / "project.json"
    pr = json.loads(pj.read_text(encoding="utf-8"))
    pr.setdefault("substances_enabled", True)
    nl = CRLF if CRLF in pj.read_bytes().decode("utf-8") else LF
    pj.write_bytes((json.dumps(pr, indent=2) + LF).replace(LF, nl).encode("utf-8"))
    print("nickname", nick)
    for r in rows:
        print(r["id"], "|", r["description"], "|", r["use_lines"])


STATUS_NAME = {"drunk": "Drunk"}
if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    if "--apply" in sys.argv:
        apply()
