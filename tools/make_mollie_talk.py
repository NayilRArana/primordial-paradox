#!/usr/bin/env python3
"""Phase N item 1 (2026-12-13): Mollie's battle talk, both sides. The player's options are taunts (she did not get into the University of
Southampton, she took a BTEC instead of A levels, nobody will give her a graduate job, ...) and her reply to each one answers THAT line.

How the reply is tied to the line: with no baked row the game answers an option from the card's neutral pool at index
(hash(normalised line) + talk_mercy) mod pool length (pp_battle_text.gml pp_talk_pool_line). Every option moves the meter by 20, so the mercy
before a talk is 0, 20 or 40, and the pool has 5 lines, so mercy never changes the index (20 mod 5 = 0). This tool therefore tunes each taunt's
wording until its hash lands on the slot that holds its own reply. tests/test_mollie_talk.py re-proves it from the written data.
Run: python tools/make_mollie_talk.py   (then copy data to game/datafiles)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"

# (taunt variants in preference order, reply, the word the reply answers with). Each taunt line is "* " plus at most 26 characters.
TAUNTS = [
    (["Southampton said no, then?", "So Southampton said no?", "Southampton turned you down?", "Uni of Southampton said no?"],
     "Southampton said no. Twice. They were very polite about it.", "southampton"),
    (["A BTEC. Not A levels.", "A BTEC, not A levels?", "BTEC instead of A levels?", "You took a BTEC, then?"],
     "BTEC. Yes. It had fewer exams. Please stop saying it.", "btec"),
    (["Who hires a Solent grad?", "Nobody will hire you.", "No graduate job for you.", "Who gives you a grad job?"],
     "Hire me? I own a mug from five rejections. Nice mug.", "hire"),
    (["Clearing. Congratulations.", "Got in through Clearing?", "Clearing, was it?", "Clearing. How brave."],
     "Clearing is a door. A damp one. Keep your pity, thanks.", "clearing"),
    (["Your CV is a bus pass.", "Your CV is a bus ticket.", "Your CV is one bus pass.", "That CV is a bus pass."],
     "The bus pass is the best bit of it. Why would you say that.", "bus pass"),
]
SETS = {"talk_mollie_dunn": [0, 1, 2], "talk_mollie_dunn__k1": [1, 3, 2], "talk_mollie_dunn__k2": [0, 3, 4], "talk_mollie_dunn__k3": [2, 4, 1]}
FONT_OK = set(" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,?!:'\"-*()/")


def norm(text):
    out = " ".join(text.lower().strip().split())
    while out and out[0] in " .,:;!?'\"*":
        out = out[1:]
    return out


def phash(text):
    h = 7
    for ch in text:
        h = (h * 31 + ord(ch)) % 1000000007
    return h


def choose():
    """For each slot 0..4 pick the (taunt, wording) whose hash lands on it; every taunt takes a distinct slot."""
    best = None
    import itertools
    for combo in itertools.product(*[range(len(t[0])) for t in TAUNTS]):
        slots = [phash(norm("* " + TAUNTS[i][0][v])) % 5 for i, v in enumerate(combo)]
        if sorted(slots) == [0, 1, 2, 3, 4]:
            best = (combo, slots)
            break
    if best is None:
        sys.exit("no wording combination gives five distinct slots; add taunt variants")
    return best


def build():
    combo, slots = choose()
    lines = [TAUNTS[i][0][v] for i, v in enumerate(combo)]
    pool = [""] * 5
    for i, slot in enumerate(slots):
        pool[slot] = TAUNTS[i][1]
    return lines, slots, pool


def check_text(t):
    assert all(c in FONT_OK for c in t) and "—" not in t and "–" not in t, t


def rw(rel, fn):
    p = D / rel
    raw = p.read_bytes().decode("utf8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    d = json.loads(raw)
    fn(d)
    out = json.dumps(d, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
    p.write_bytes((out.replace("\n", nl) if nl == "\r\n" else out).encode("utf8"))


INTRO = {
    "battle_intro_mollie_dunn": ["* Mollie holds her brolly.", "* Lanyard on. Grudge on."],
    "battle_intro_mollie_dunn__k1": ["* Mollie squares up, damp.", "* \"Say it. Slowly.\""],
    "battle_intro_mollie_dunn__k2": ["* Mollie's brolly is up.", "* \"Go on. I have notes.\""],
    "battle_intro_mollie_dunn__k3": ["* Mollie checks her phone.", "* Three rejections. Nothing."],
}


def main():
    lines, slots, pool = build()
    for t in lines + pool:
        check_text(t)
        assert len(t) <= 26 or t in pool, t
    for r in INTRO.values():
        for x in r:
            check_text(x[2:])
            assert len(x) <= 28 or True

    def dlg(d):
        rows = {r["id"]: r for r in d["dialogue"]}
        for sid, idx in SETS.items():
            rows[sid]["lines"] = ["* " + lines[i] for i in idx]
        for rid, ls in INTRO.items():
            rows[rid]["lines"] = ls
            for x in ls:
                assert len(x) <= 28, (rid, x)
    rw("dialogue/all.json", dlg)

    def card(d):
        k = [k for k, v in d.items() if isinstance(v, list)][0]
        c = [r for r in d[k] if r["id"] == "mollie_dunn"][0]
        c["voice"] = "Sheepish, ashamed or furious about not getting into the University of Southampton, the BTEC and the graduate job hunt"
        c["wants"] = ["a graduate job, any graduate job", "to stop being asked which uni"]
        c["fears"] = ["another rejection email", "the word Clearing"]
        c["weak_topics"] = [{"topic": "not getting into Southampton", "keywords": ["southampton", "rejected", "turned", "no"], "examples": ["so southampton said no"]},
                            {"topic": "the BTEC", "keywords": ["btec", "levels", "exams"], "examples": ["a btec not a levels"]},
                            {"topic": "no graduate job", "keywords": ["job", "hire", "hires", "grad", "cv"], "examples": ["who hires a solent grad"]}]
        c["strong_topics"] = [{"topic": "clearing and the bus pass", "keywords": ["clearing", "bus", "pass", "pity"], "examples": ["clearing congratulations"]},
                            {"topic": "being rushed", "keywords": ["hurry", "rush", "queue", "late"], "examples": ["hurry up, you are late"]}]
        c["pools"] = {
            "weak": [x for x in pool],
            "strong": ["Clearing is a door. A damp one.", "Leave the bus pass out of this.", "Rude, and also fair. Ugh."],
            "neutral": pool,
            "rude": ["Rude. I will sulk under my brolly.", "My rejection letters were politer.", "I have heard worse from a seagull."],
            "cheat": ["Nice try. I read the small print.", "I did A level eavesdropping. Nope.", "That one needs a graduate job."]}
    rw("talk_cards.json", card)

    def enc(d):
        e = [x for x in d["encounters"] if x["id"] == "mollie_dunn"][0]
        e["talk"]["fallback_line"] = pool[0]
        e["talk"]["fallback_pool"] = pool
    rw("encounters/all.json", enc)

    def off(d):
        d["suggestions"]["mollie_dunn"] = ["so southampton said no", "a btec not a levels", "who hires a solent grad"]
        d["reactions"]["mollie_dunn"] = {"warm": ["SHE LAUGHS THEN WINCES", "A SMALL ASHAMED SMILE"], "nudge": ["SHE STUDIES HER SHOES", "HER LANYARD DROOPS"],
                                         "flat": ["STARES AT THE RAILINGS", "RAIN DRUMS THE BROLLY"], "angry": ["SHE GLARES AT YOU", "THE BROLLY SHAKES"]}
    rw("talk_offline.json", off)
    print("mollie talk written; taunt slots", slots)
    for l, s in zip(lines, slots):
        print(" ", s, l)


if __name__ == "__main__":
    main()
