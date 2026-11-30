"""Batch (b) of the 2026-12-01 Ember spend: draft and judge dialogue boxes, then apply the winners.

For each pedestrian and police dialogue row (intro, talk, win and the three kill tiers) Ember drafts
5 candidate boxes (plain numbered list, tone examples inside the prompt; JSON requests fail), three
independent judge calls vote on a shuffled list that includes the current text, and a candidate
replaces the current text only when it wins a majority. Nothing for percy or morgan is touched.

    python tools/ember_spend_dialogue.py draft     # calls Ember, writes knowledge/ember_spend_dialogue.json
    python tools/ember_spend_dialogue.py apply     # backs up and writes data/dialogue/all.json
"""
import concurrent.futures
import json
import os
import random
import re
import shutil
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["PP_TRACE_PURPOSE"] = "dialogue draft and judge 2026-12-01"
import meta_client as m  # noqa: E402
import ember_trace  # noqa: E402

MODEL = "muse-ember-1.0"
DLG = os.path.join(ROOT, "data", "dialogue", "all.json")
PROPOSALS = os.path.join(ROOT, "knowledge", "ember_spend_dialogue.json")
LOG = os.path.join(ROOT, "knowledge", "polish_ember_log_spend.md")
LINE_MAX = 28
STOP_USD = 9.0

ID_RE = re.compile(r"^(battle_intro|talk)_((?:ped|police)_[a-z_]+?)(__k[123])?$|^((?:ped|police)_[a-z_]+?)_win_(kill|spare)$")
TIER_HELP = {
    "": "the first meeting, nobody here has heard of the player",
    "__k1": "the player has already beaten up a few people in town; the character is wary and has heard something",
    "__k2": "the player has killed several people; the character is visibly scared and tries to hide it with a small human habit",
    "__k3": "the player is a known killer; the character is terrified, trying to slip away, and the town is going quiet",
}
KIND_HELP = {
    "battle_intro": "narration shown when the battle starts: who this person is, what they want, what they fear",
    "talk": "narration shown when the player uses the TALK command on them",
    "win_kill": "narration after the player kills them (grim but comic, nothing graphic)",
    "win_spare": "narration after the player spares them (warm, dry, a little absurd)",
}
BAD = re.compile("[\u2013\u2014]|--")


def spend_ok():
    total = ember_trace.competition_ember_usd()
    return total < STOP_USD, total


def load_rows():
    with open(DLG, "r", encoding="utf-8") as h:
        return json.load(h)


def parse_id(rid):
    mo = ID_RE.match(rid)
    if not mo:
        return None
    if mo.group(1):
        return {"kind": mo.group(1), "char": mo.group(2), "tier": mo.group(3) or ""}
    return {"kind": "win_" + mo.group(5), "char": mo.group(4), "tier": ""}


def valid_box(lines, count):
    if len(lines) != count:
        return False
    for ln in lines:
        if not ln.startswith("* ") or len(ln) > LINE_MAX or len(ln) < 5:
            return False
        if BAD.search(ln) or not all(32 <= ord(c) < 127 for c in ln):
            return False
        if ln.endswith(" -") or "  " in ln:
            return False
    return True


def parse_boxes(text, count):
    boxes = []
    for raw in text.splitlines():
        raw = raw.strip()
        mo = re.match(r"^\d+[.)]\s*(.+)$", raw)
        if not mo:
            continue
        body = mo.group(1).strip()
        parts = [p.strip() for p in body.split(" / ")]
        parts = [p if p.startswith("* ") else "* " + p for p in parts]
        if valid_box(parts, count):
            boxes.append(parts)
    return boxes


def char_context(by, char):
    out = []
    for key in ("battle_intro_%s", "talk_%s", "%s_win_kill", "%s_win_spare"):
        row = by.get(key % char)
        if row:
            out.append("%s: %s" % (key % char, " / ".join(row["lines"])))
    return "\n".join(out)


def gen_prompt(by, rid, info, row):
    n = len(row["lines"])
    other = [r for r in by.values() if r["id"].startswith(info["kind"] + "_") and r["id"] != rid
             and len(r["lines"]) == n and "ped_" in r["id"] and "__k" not in r["id"]]
    random.Random(rid).shuffle(other)
    tone = "\n".join("%d. %s" % (i + 1, " / ".join(o["lines"])) for i, o in enumerate(other[:3]))
    label = info["char"].replace("ped_", "").replace("police_", "police ").replace("_", " ")
    return (
        "You write NES-style JRPG text boxes for a comic game set in modern Southampton, England "
        "(deadpan British humour, short and concrete, no dashes, plain ASCII).\n"
        "Character: %s. Box type: %s. Situation: %s.\n"
        "Current box for this slot: %s\n"
        "Other lines of this character, for voice:\n%s\n"
        "Write 5 new, better alternatives for this slot. Each alternative is exactly %d lines, "
        "every line starts with '* ' and is at most %d characters including that prefix, and the "
        "lines of one alternative are joined with ' / ' on one numbered row. A line that cuts a word "
        "in half is a defect. Reply with a plain numbered list 1 to 5 and nothing else. Tone examples "
        "of other characters' boxes in the same slot:\n%s"
        % (label, KIND_HELP[info["kind"]], TIER_HELP[info["tier"]], " / ".join(row["lines"]),
           char_context(by, info["char"]), n, LINE_MAX, tone))


def judge_prompt(info, options):
    label = info["char"].replace("ped_", "").replace("police_", "police ").replace("_", " ")
    body = "\n".join("%d. %s" % (i + 1, " / ".join(o)) for i, o in enumerate(options))
    return (
        "You are an editor for a comic NES JRPG set in Southampton, England. Pick the best text box "
        "for character '%s', box type '%s', situation: %s. Criteria: funny in a dry British way, "
        "specific to this character, matches the situation, reads as whole sentences (a word cut "
        "off mid way is a defect), and no repetition of the other lines.\n%s\n"
        "Reply with a plain numbered ranking of the best three option numbers, then a final line "
        "exactly like 'BEST: 3'. Example reply:\n1. 4 funniest\n2. 2 clean\n3. 1 fine\nBEST: 4"
        % (label, info["kind"], TIER_HELP[info["tier"]], body))


def do_one(args):
    by, rid = args
    row = by[rid]
    info = parse_id(rid)
    n = len(row["lines"])
    try:
        text = m.chat([{"role": "user", "content": gen_prompt(by, rid, info, row)}], model=MODEL)
    except Exception as exc:  # noqa: BLE001
        return {"id": rid, "error": m.redact(str(exc))[:160]}
    cands = parse_boxes(text, n)
    seen, uniq = set(), []
    for c in cands:
        k = "|".join(c)
        if k not in seen and c != row["lines"]:
            seen.add(k)
            uniq.append(c)
    if not uniq:
        return {"id": rid, "old": row["lines"], "new": None, "note": "no valid candidates",
                "raw": text[:400]}
    votes = Counter()
    options = [row["lines"]] + uniq
    for j in range(3):
        order = list(range(len(options)))
        random.Random("%s:%d" % (rid, j)).shuffle(order)
        shown = [options[i] for i in order]
        try:
            reply = m.chat([{"role": "user", "content": judge_prompt(info, shown)}], model=MODEL)
        except Exception:  # noqa: BLE001
            continue
        mo = re.search(r"BEST:\s*(\d+)", reply)
        if mo:
            pick = int(mo.group(1)) - 1
            if 0 <= pick < len(shown):
                votes[order[pick]] += 1
    winner = None
    if votes:
        top, cnt = votes.most_common(1)[0]
        if cnt >= 2 and top != 0:
            winner = top
    return {"id": rid, "old": row["lines"], "new": options[winner] if winner else None,
            "votes": {"|".join(options[k]): v for k, v in votes.items()},
            "candidates": uniq}


def draft(limit=None):
    ok, total = spend_ok()
    if not ok:
        print("stop: spend %.4f" % total)
        return 1
    data = load_rows()
    by = {r["id"]: r for r in data["dialogue"]}
    ids = [r["id"] for r in data["dialogue"] if parse_id(r["id"]) and "lines" in r
           and "percy" not in r["id"] and "morgan" not in r["id"]]
    if limit:
        ids = ids[:limit]
    print("rows", len(ids))
    out = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for res in pool.map(do_one, [(by, i) for i in ids]):
            out.append(res)
    with open(PROPOSALS, "w", encoding="utf-8", newline="\n") as h:
        json.dump(out, h, indent=2)
    won = [r for r in out if r.get("new")]
    errs = [r for r in out if r.get("error")]
    print("rows", len(out), "winners", len(won), "errors", len(errs))
    log = ["", "# Spend batch (b): dialogue draft and judge 2026-12-01", "",
           "%d rows drafted (5 candidates each) and judged 3 times; %d replaced; details in "
           "knowledge/ember_spend_dialogue.json." % (len(out), len(won)), ""]
    for r in won[:40]:
        log.append("- %s: %s -> %s" % (r["id"], " / ".join(r["old"]), " / ".join(r["new"])))
    with open(LOG, "a", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(log) + "\n")
    return 0


def apply():
    props = json.load(open(PROPOSALS, "r", encoding="utf-8"))
    bak = DLG + ".bak-20261201-ember"
    if not os.path.exists(bak):
        shutil.copy(DLG, bak)
    data = load_rows()
    by = {r["id"]: r for r in data["dialogue"]}
    n = 0
    for p in props:
        if p.get("new") and by[p["id"]]["lines"] == p["old"]:
            by[p["id"]]["lines"] = p["new"]
            n += 1
    with open(DLG, "w", encoding="utf-8", newline="\n") as h:
        h.write(json.dumps(data, indent=2) + "\n")
    print("applied", n)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "draft"
    if cmd == "draft":
        sys.exit(draft(int(sys.argv[2]) if len(sys.argv) > 2 else None))
    sys.exit(apply())
