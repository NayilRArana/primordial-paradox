"""Calm quay pedestrians (2026-11-30). Phase 1 --fetch: ask Muse Ember (plain text numbered lists, two calls per type)
and cache the raw replies in knowledge/ped_ember_cache.json, logging to knowledge/polish_ember_log_calm.md.
Phase 2 --apply: clean the text (ASCII, no dashes, column limits) and upsert enemy, encounter, dialogue, talk card,
offline reaction rows. Every apply starts from the .bak-20261130-calm copies, so it is idempotent.
Usage: python tools/gen_pedestrians.py --fetch ; python tools/gen_pedestrians.py --apply ; python tools/sync_data.py"""
import json
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from ped_roster import ROSTER  # noqa: E402

D = ROOT / "data"
CACHE = ROOT / "knowledge" / "ped_ember_cache.json"
LOG = ROOT / "knowledge" / "polish_ember_log_calm.md"
BAK = ".bak-20261130-calm"
LF, CRLF = chr(10), chr(13) + chr(10)
STYLE = ("Comic retro NES RPG, affectionate and observational, safe for a competition, never hateful, no slurs, "
         "no demeaning stereotype; humour from situations, food, weather and habits. Plain ASCII, no dashes.")

PROMPT_A = STYLE + " Character: {brief}. Narration lines start with '* ' and are at most 26 characters including it. Examples: '* A gull eyes your chips.' '* It thinks this is a cafe.' 'SQUAWK. ALMOST POLITE.' Never give the character a personal name; say he, she, they or the role. Be specific to this character and make every line funny, not generic. Do not copy the examples. Reply ONLY a numbered list 1 to 43:\n" + """1-3 intro narration (who they are, what they want, what they fear)
4-6 you talk to them (narration)
7-8 you beat them (narration)
9-11 you spare them (narration)
12-14 intro when you have hurt a few people: they are wary (narration)
15-17 intro when you have hurt many people: they are frightened (narration)
18-20 intro when you are a menace: terrified, they want to leave (narration)
21-23 talk, wary version (narration)
24-26 talk, frightened version (narration)
27-29 talk, terrified version (narration)
30-31 reaction warm, UPPERCASE max 26 chars, no star
32-33 reaction nudge, UPPERCASE
34-35 reaction flat, UPPERCASE
36-37 reaction angry, UPPERCASE
38 attack telegraph UPPERCASE max 24 chars like 'BIN LIDS FLY OPEN'
39 waiting line UPPERCASE max 28 like 'THE COOK SQUINTS AT YOU'
40 refusal lowercase max 24 like 'wants one more bun'
41-43 kind sentences the player may type, lowercase, include the word friend and please or thanks, like 'hello friend please share chips'"""

PROMPT_B = STYLE + " Character: {brief}. Spoken lines are first person, at most 28 characters, mixed case. Examples: 'Chip! You said chip!' 'Pest? I am a gull.' Be specific to this character, funny, no personal names. Do not copy the examples. Reply ONLY a numbered list 1 to 22:\n" + """1-3 lines when the player mentions things they love
4-6 lines when the player pokes a sore spot
7-9 neutral lines
10-12 lines to a rude player
13-15 lines to a player using clever tricks
16 four lowercase single keywords about things they love, comma separated
17 four lowercase single keywords about their sore spots, comma separated
18 what they want, 5 words max
19 what they fear, 5 words max
20 their voice in 8 words
21 loved topic name, 3 words
22 sore topic name, 3 words"""


def ask(prompt):
    import meta_client
    for attempt in range(3):
        try:
            return meta_client.chat([{"role": "user", "content": prompt}])
        except Exception as exc:  # noqa: BLE001
            time.sleep(3 + attempt * 4)
            err = str(exc)[:120]
    return "ERROR " + err


def parse(text):
    out = {}
    for ln in text.splitlines():
        m = re.match(r"^\s*(\d+)[.)]\s*(.*)$", ln)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out


def fetch():
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    jobs = []
    for pid, row in ROSTER.items():
        for tag, tpl, need in (("A", PROMPT_A, 43), ("B", PROMPT_B, 22)):
            key = pid + ":" + tag
            if key in cache and len(parse(cache[key])) >= need - 2 and not cache[key].startswith("ERROR"):
                continue
            jobs.append((key, tpl.format(brief=row[7])))

    def run(job):
        return job[0], job[1], ask(job[1])
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(run, jobs))
    with LOG.open("a", encoding="utf-8", newline="\n") as log:
        for key, prompt, reply in results:
            cache[key] = reply
            log.write("## Ember call %s (2026-11-30)" % key + LF + LF + "Prompt: " + prompt[:260].replace(LF, " ") + LF + LF + "Reply:" + LF + reply + LF + LF)
    CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8", newline="\n")
    bad = [k for k in cache if cache[k].startswith("ERROR")]
    print("fetched", len(results), "errors", bad)


def clean(s, limit, star=False, upper=False, lower=False):
    s = s.replace("’", "'").replace("‘", "'").replace("“", "").replace("”", "").replace('"', "")
    s = re.sub(r"[\u2013\u2014]", ", ", s).replace(" - ", ", ").replace("-", " ")
    s = s.encode("ascii", "ignore").decode()
    s = re.sub(r"\*+", "", s).strip()
    s = re.sub(r"\s+", " ", s)
    if upper:
        s = s.upper()
    if lower:
        s = s.lower()
    pre = "* " if star else ""
    s = s.rstrip(" ,;:")
    words = s.split(" ")
    while len(pre + " ".join(words)) > limit and len(words) > 1:
        words.pop()
    s = " ".join(words).rstrip(" ,;:")
    if s.endswith((" and", " the", " a", " to", " of", " with", " for")):
        s = s.rsplit(" ", 1)[0]
    return (pre + s)[:limit]


def build(pid, row, a, b):
    g = lambda d, i, dflt: d.get(i) or dflt  # noqa: E731
    n = lambda i, dflt="* It waits": clean(g(a, i, dflt), 28, star=True)  # noqa: E731
    name, hp, amin, amax, pattern, element, inflicts, brief = row
    short = name.split()[-1].lower()
    d = {
        "intro": [n(1), n(2), n(3)], "talk": [n(4), n(5), n(6)], "kill": [n(7), n(8)], "spare": [n(9), n(10), n(11)],
        "intro_k": [[n(12), n(13), n(14)], [n(15), n(16), n(17)], [n(18), n(19), n(20)]],
        "talk_k": [[n(21), n(22), n(23)], [n(24), n(25), n(26)], [n(27), n(28), n(29)]],
    }
    up = lambda i, lim=26: re.sub(r"[^A-Z .,'?!]", "", clean(g(a, i, "THEY CONSIDER IT"), lim, upper=True)).strip()  # noqa: E731
    react = {"warm": [up(30), up(31)], "nudge": [up(32), up(33)], "flat": [up(34), up(35)], "angry": [up(36), up(37)]}
    tele = up(38, 24)
    wait = up(39, 28)
    refusal = clean(g(a, 40, "still wants a chat"), 28, lower=True)
    kwl = [w for w in re.findall(r"[a-z]{3,}", g(b, 16, "tea food friend nice").lower())][:5] or ["tea", "food"]
    kwl = (kwl + kwl + kwl)[:max(len(kwl), 4) + 2]
    lead = ("hello friend please", "thanks friend glad to", "kind friend please")
    sugg = [clean("%s %s and %s" % (lead[i], kwl[i], kwl[i + 1]), 44, lower=True) for i in range(3)]
    pl = lambda i: clean(g(b, i, "Hm. Go on then."), 28)  # noqa: E731
    pools = {"weak": [pl(1), pl(2), pl(3)], "strong": [pl(4), pl(5), pl(6)], "neutral": [pl(7), pl(8), pl(9)],
             "rude": [pl(10), pl(11), pl(12)], "cheat": [pl(13), pl(14), pl(15)]}
    kw = lambda i, dflt: [w for w in re.findall(r"[a-z]{3,}", g(b, i, dflt).lower())][:5] or dflt.split()  # noqa: E731
    card = {"id": pid, "enemy": pid, "phase": "", "version": 1,
            "voice": clean(g(b, 20, "Friendly, local, short sentences"), 90),
            "wants": [clean(g(b, 18, "a quiet day"), 40), "a calm day on the quay"], "fears": [clean(g(b, 19, "a loud scene"), 40), "a scene in public"],
            "weak_topics": [{"topic": clean(g(b, 21, "their favourite thing"), 30).lower(), "keywords": kw(16, "tea food friend nice"),
                             "examples": [sugg[0]]},
                            {"topic": "a good cuppa", "keywords": ["tea", "cuppa", "biscuit", "kettle"], "examples": [sugg[2]]}],
            "strong_topics": [{"topic": clean(g(b, 22, "a sore spot"), 30).lower(), "keywords": kw(17, "rude loud late wrong"),
                               "examples": [sugg[1]]},
                              {"topic": "being rushed", "keywords": ["hurry", "rush", "queue", "late"], "examples": ["hurry up, you are late"]}],
            "pools": pools}
    return d, react, tele, wait, refusal, sugg, card


def restore(rel):
    src = D / (rel + BAK)
    if not src.exists():
        shutil.copyfile(D / rel, src)
    shutil.copyfile(src, D / rel)


def append_rows(rel, rows):
    path = D / rel
    raw = path.read_bytes().decode("utf-8")
    nl = CRLF if CRLF in raw else LF
    text = raw.replace(CRLF, LF)
    end = text.rindex(LF + "  ]")
    body = ("," + LF).join(LF.join("    " + ln for ln in json.dumps(r, indent=2).split(LF)) for r in rows)
    text = text[:end] + "," + LF + body + text[end:]
    path.write_bytes(text.replace(LF, nl).encode("utf-8"))


def apply():
    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    for rel in ("enemies/all.json", "encounters/all.json", "dialogue/all.json", "talk_cards.json", "talk_offline.json"):
        restore(rel)
    enemies, encs, dlg, cards = [], [], [], []
    off = json.loads((D / "talk_offline.json").read_text(encoding="utf-8"))
    nlt = CRLF if CRLF in (D / "talk_offline.json").read_bytes().decode("utf-8") else LF
    seed = 202611300
    summary = []
    for idx, (pid, row) in enumerate(ROSTER.items()):
        a, b = parse(cache[pid + ":A"]), parse(cache[pid + ":B"])
        d, react, tele, wait, refusal, sugg, card = build(pid, row, a, b)
        name, hp, amin, amax, pattern, element, inflicts, brief = row
        en = {"id": pid, "name": name, "max_hp": hp, "attack": {"min": amin, "max": amax}, "sprite": "spr_pp_sailor",
              "element": element, "route_kind": "regular", "patterns": [pattern], "talk_dialogue": "talk_" + pid,
              "trust_to_spare": 3, "spare_hp_percent": 25, "rewards": [{"kind": "health", "count": 1 + (hp >= 20)}],
              "telegraph_line": tele, "spare_hint": "{n} MORE TALKS TO WIN THEM", "spare_ready_hint": "THEY WILL ACCEPT MERCY",
              "spare_refusal": refusal}
        if inflicts:
            en["inflicts_on_hit"] = inflicts
        enemies.append(en)
        dlg += [{"id": "battle_intro_" + pid, "speaker": "narrator", "lines": d["intro"]},
                {"id": "talk_" + pid, "speaker": "narrator", "lines": d["talk"]},
                {"id": pid + "_win_kill", "speaker": "narrator", "lines": d["kill"]},
                {"id": pid + "_win_spare", "speaker": "narrator", "lines": d["spare"]}]
        for k in range(3):
            dlg.append({"id": "battle_intro_%s__k%d" % (pid, k + 1), "speaker": "narrator", "lines": d["intro_k"][k]})
            dlg.append({"id": "talk_%s__k%d" % (pid, k + 1), "speaker": "narrator", "lines": d["talk_k"][k]})
        seed += 1
        encs.append({"id": "walk_" + pid[4:], "background": "quay_town", "name": name, "enemies": [pid], "seed": seed,
                     "music": "PP-04", "intro_dialogue": "battle_intro_" + pid, "win_dialogue_kill": pid + "_win_kill",
                     "win_dialogue_spare": pid + "_win_spare", "lose_dialogue": "battle_lose", "trust_per_talk": 1,
                     "flags_on_kill": [], "flags_on_spare": [], "unlock_exempt": True, "pedestrian": True,
                     "talk": {"card": pid, "card_home": "data/talk_cards.json, id " + pid, "options_dialogue": "talk_" + pid,
                              "option_count": 3, "mercy_per_option": 20, "mercy_to_spare": 60, "talks_to_spare": 3,
                              "fallback_line": card["pools"]["neutral"][0], "fallback_delta": 0, "fallback_mood": "guarded",
                              "fallback_pool": card["pools"]["neutral"],
                              "fallback_rule": "index = (fnv1a32(normalised line) + mercy before the change) modulo the pool length, no RNG anywhere"}})
        cards.append(card)
        off["reactions"][pid] = react
        off["waiting"][pid] = wait
        off["suggestions"][pid] = sugg
        summary.append((pid, d["intro"][0], react["warm"][0]))
    ej = json.loads((D / "enemies/all.json").read_text(encoding="utf-8"))
    ej["enemies"] += enemies
    (D / "enemies/all.json").write_text(json.dumps(ej, indent=2) + LF, encoding="utf-8", newline="\n")
    append_rows("dialogue/all.json", dlg)
    append_rows("encounters/all.json", encs)
    append_rows("talk_cards.json", cards)
    (D / "talk_offline.json").write_bytes((json.dumps(off, indent=2) + LF).replace(LF, nlt).encode("utf-8"))
    for s in summary:
        print(s)
    print("pedestrians", len(enemies), "dialogue rows", len(dlg))


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    if "--apply" in sys.argv:
        apply()
