"""Police rows for the WANTED / HEAT system (2026-12-01). --fetch asks Muse Ember (plain text numbered lists, two calls per
type, cached in knowledge/police_ember_cache.json); --apply upserts enemy, encounter, dialogue, talk card and offline
reaction rows (idempotent: rows whose id starts with police_ are dropped and rebuilt) reusing tools/gen_pedestrians.py
cleaners and row builder. Hand written deadpan intro pages come from tools/police_roster.py INTRO.
Usage: python tools/gen_police.py --fetch ; python tools/gen_police.py --apply ; python -I tools/sync_data.py"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_pedestrians as gp  # noqa: E402
from police_roster import ROSTER, INTRO  # noqa: E402

D = ROOT / "data"
CACHE = ROOT / "knowledge" / "police_ember_cache.json"
LF, CRLF = gp.LF, gp.CRLF
STYLE = ("Comic retro NES RPG set in Southampton, deadpan understated British police voice (dry, polite, procedural), "
         "safe for a competition, no slurs, no real police force named, humour from understatement and procedure. Plain ASCII, no dashes.")
PA = gp.PROMPT_A.replace(gp.STYLE, STYLE)
PB = gp.PROMPT_B.replace(gp.STYLE, STYLE)


NOUN = {"police_pcso": "The PCSO", "police_constable": "The Constable", "police_dog_unit": "The handler",
        "police_armed": "The officer", "police_riot": "The shield line", "police_inspector": "The Inspector"}
BAD = __import__("re").compile(r"chip|gull|ferry|bun|bins?|pastr|seagull", __import__("re").I)
GENERIC_N = ["* He notes it down.", "* The radio crackles.", "* It stays procedural."]
GENERIC_R = ["NOTED, SIR.", "I WILL LOG THAT.", "VERY GOOD, SIR.", "STAY CALM, SIR."]


def sanitize(d, react, card, wait, sugg):
    """Drop Ember lines that bled in from the pedestrian examples (chips, gulls, ferries) and swap in plain police lines."""
    for key in ("talk", "kill", "spare"):
        d[key] = [x if not BAD.search(x) else GENERIC_N[i % 3] for i, x in enumerate(d[key])]
    for key, lst in react.items():
        react[key] = [x if not BAD.search(x) else GENERIC_R[i % 4] for i, x in enumerate(lst)]
    for key, lst in card["pools"].items():
        card["pools"][key] = [x if not BAD.search(x) else "I will log that, sir." for x in lst]
    card["wants"] = [x for x in card["wants"] if not BAD.search(x)] or ["a quiet quay"]
    card["fears"] = [x for x in card["fears"] if not BAD.search(x)] or ["a long night"]


PHASE_TEXT = [(["* \"One question at a time.\"", "* \"Where were you, sir?\"", "* He clicks his pen."],
               ["* The Inspector sighs.", "* \"Armed unit, then.\"", "* A red dot appears."]),
              (["* \"I have a file on you.\"", "* \"It is quite thick.\"", "* He sips his tea."],
               ["* He raises a hand.", "* \"Shields, please.\"", "* A line forms behind."]),
              (["* \"Nearly done, sir.\"", "* \"Just the paperwork.\"", "* He yawns."],
               ["* The tea goes cold.", "* \"Let us close this.\"", "* The file is open."])]


def fetch():
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    jobs = []
    for pid, row in ROSTER.items():
        for tag, tpl, need in (("A", PA, 43), ("B", PB, 22)):
            key = pid + ":" + tag
            if key in cache and len(gp.parse(cache[key])) >= need - 2 and not cache[key].startswith("ERROR"):
                continue
            jobs.append((key, tpl.format(brief=row[8])))
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda j: (j[0], gp.ask(j[1])), jobs))
    for key, reply in results:
        cache[key] = reply
    CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8", newline="\n")
    print("fetched", len(results), "errors", [k for k in cache if cache[k].startswith("ERROR")])


def drop_police(rel, key):
    path = D / rel
    raw = path.read_bytes().decode("utf-8")
    nl = CRLF if CRLF in raw else LF
    data = json.loads(raw)
    data[key] = [r for r in data[key] if not str(r.get("id", "")).startswith(("police_", "battle_intro_police_", "talk_police_"))
                 and not str(r.get("id", "")).startswith("walk_police")]
    return data, nl


def write_json(rel, data, nl):
    (D / rel).write_bytes((json.dumps(data, indent=2) + LF).replace(LF, nl).encode("utf-8"))


def apply():
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    enemies, nl_e = drop_police("enemies/all.json", "enemies")
    encs, nl_c = drop_police("encounters/all.json", "encounters")
    dlg, nl_d = drop_police("dialogue/all.json", "dialogue")
    dlg["dialogue"] = [r for r in dlg["dialogue"] if "_police_" not in r["id"] and not r["id"].startswith("police_")]
    cards, nl_t = drop_police("talk_cards.json", "cards") if False else (None, None)
    tc_raw = (D / "talk_cards.json").read_bytes().decode("utf-8")
    nl_t = CRLF if CRLF in tc_raw else LF
    tc = json.loads(tc_raw)
    tkey = [k for k, v in tc.items() if isinstance(v, list)][0]
    tc[tkey] = [r for r in tc[tkey] if not str(r.get("id", "")).startswith("police_")]
    off_raw = (D / "talk_offline.json").read_bytes().decode("utf-8")
    nl_o = CRLF if CRLF in off_raw else LF
    off = json.loads(off_raw)
    for sect in ("reactions", "waiting", "suggestions"):
        for k in [k for k in off[sect] if k.startswith("police_")]:
            del off[sect][k]
    seed = 202612010
    for pid, row in ROSTER.items():
        name, hp, amin, amax, pats, element, kind, sprite, brief = row
        a, b = gp.parse(cache.get(pid + ":A", "")), gp.parse(cache.get(pid + ":B", ""))
        d, react, tele, wait, refusal, sugg, card = gp.build(pid, (name, hp, amin, amax, pats[0], element, "", brief), a, b)
        intro = INTRO[pid]
        noun = NOUN[pid]
        d["talk_k"] = [[("* %s watches your hands." % noun)[:28], "* \"Slowly, sir.\"", "* It stays civil."],
                       [("* %s does not blink." % noun)[:28], "* The radio hisses numbers.", "* Your file grows."],
                       [("* %s has stopped talking." % noun)[:28], "* The cordon is closing.", "* Nobody is surprised."]]
        sanitize(d, react, card, wait, sugg)
        for i, page in enumerate(intro):
            assert len(page) <= 3 and all(len(x) <= 28 and "-" not in x for x in page), (pid, page)
        en = {"id": pid, "name": name, "max_hp": hp, "attack": {"min": amin, "max": amax}, "sprite": sprite, "element": element,
              "route_kind": kind, "patterns": pats, "talk_dialogue": "talk_" + pid, "trust_to_spare": 3, "spare_hp_percent": 25,
              "rewards": [{"kind": "health", "count": 1 + (hp >= 30)}], "telegraph_line": tele,
              "spare_hint": "{n} MORE TALKS TO STAND HIM DOWN", "spare_ready_hint": "HE LOWERS HIS GUARD. SPARE.", "spare_refusal": refusal}
        if kind == "boss":
            en["rewards"] = [{"kind": "health", "count": 3}]
            en["phases"] = [{"hp_at_or_below": 70, "pattern_id": "police_aimed_volley", "attack": {"min": 4, "max": 5}},
                            {"hp_at_or_below": 40, "pattern_id": "police_shield_wall", "attack": {"min": 4, "max": 6}},
                            {"hp_at_or_below": 20, "pattern_id": "police_inspector_finale", "attack": {"min": 5, "max": 6}}]
        if pid in ("police_armed", "police_riot", "police_inspector"):
            en["mercy_bands"] = [{"min": 0, "speed_mult": 1.0, "fx_power": 1}, {"min": 34, "speed_mult": 1.1, "fx_power": 2},
                                 {"min": 67, "speed_mult": 1.2, "fx_power": 3}]
        enemies["enemies"].append(en)
        dlg["dialogue"] += [{"id": "battle_intro_" + pid, "speaker": "narrator", "lines": intro[0]},
                            {"id": "talk_" + pid, "speaker": "narrator", "lines": d["talk"]},
                            {"id": pid + "_win_kill", "speaker": "narrator", "lines": d["kill"]},
                            {"id": pid + "_win_spare", "speaker": "narrator", "lines": d["spare"]}]
        for k in range(3):
            dlg["dialogue"].append({"id": "battle_intro_%s__k%d" % (pid, k + 1), "speaker": "narrator", "lines": intro[k + 1]})
            dlg["dialogue"].append({"id": "talk_%s__k%d" % (pid, k + 1), "speaker": "narrator", "lines": d["talk_k"][k]})
        seed += 1
        flags = ["police_inspector_done"] if kind == "boss" else []
        encs["encounters"].append({"id": pid, "background": "quay_town", "name": name, "enemies": [pid], "seed": seed,
                     "music": "PP-04", "intro_dialogue": "battle_intro_" + pid, "win_dialogue_kill": pid + "_win_kill",
                     "win_dialogue_spare": pid + "_win_spare", "lose_dialogue": "battle_lose", "trust_per_talk": 1,
                     "flags_on_kill": flags, "flags_on_spare": flags, "unlock_exempt": True, "police": True,
                     "talk": {"card": pid, "card_home": "data/talk_cards.json, id " + pid, "options_dialogue": "talk_" + pid,
                              "option_count": 3, "mercy_per_option": 20, "mercy_to_spare": 60, "talks_to_spare": 3,
                              "fallback_line": card["pools"]["neutral"][0], "fallback_delta": 0, "fallback_mood": "guarded",
                              "fallback_pool": card["pools"]["neutral"],
                              "fallback_rule": "index = (fnv1a32(normalised line) + mercy before the change) modulo the pool length, no RNG anywhere"}})
        if kind == "boss":
            for n, (tk, ln) in enumerate(PHASE_TEXT, 1):
                for line in tk + ln:
                    assert len(line) <= 28 and "-" not in line, line
                dlg["dialogue"] += [{"id": "talk_%s_phase%d" % (pid, n), "speaker": "narrator", "lines": tk},
                                    {"id": "%s_phase%d_line" % (pid, n), "speaker": "narrator", "lines": ln}]
                en["phases"][n - 1]["talk_set"] = "talk_%s_phase%d" % (pid, n)
                en["phases"][n - 1]["line_id"] = "%s_phase%d_line" % (pid, n)
        tc[tkey].append(card)
        off["reactions"][pid] = react
        off["waiting"][pid] = wait
        off["suggestions"][pid] = sugg
    write_json("enemies/all.json", enemies, nl_e)
    write_json("encounters/all.json", encs, nl_c)
    write_json("dialogue/all.json", dlg, nl_d)
    write_json("talk_cards.json", tc, nl_t)
    write_json("talk_offline.json", off, nl_o)
    print("police rows:", len(ROSTER))


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    if "--apply" in sys.argv:
        apply()
