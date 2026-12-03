"""Intro polish 2026-11-29: touches only the intro scene rows, the c_* boxes and data/intro_text.json."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rw(rel, fn):
    p = os.path.join(ROOT, rel)
    raw = open(p, encoding="utf-8", newline="").read()
    d = json.loads(raw)
    fn(d)
    open(p, "w", encoding="utf-8", newline="").write(json.dumps(d, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))

LINES = {
 "c_carpark_engine": ["* The engine ticks, cooling.", "* Top deck. Wind howling."],
 "c_konrad_floor": ["Top deck, of course.", "Bags up. I'll lock the car."],
 "c_zander_bags": ["Konrad, it's a car park.", "The door's right there."],
 "c_urien_call": ["Excuse me! Could you wait?", "I can't manage the stairs."],
 "c_urien_plea": ["The lift broke on Tuesday.", "I'm on the third floor.", "And I've a bag to carry."],
 "c_konrad_flat": ["We have our own bags."],
 "c_urien_one_bag": ["Just one bag, that's all.", "It's my wife's things.", "I can't manage it alone."],
 "c_zander_helps": ["Give it here. I'll take it.", "Two minutes. I'll be quick."],
 "c_konrad_keys": ["Zander. Get in the car.", "We're driving south. Now.", "I'll explain on the road."],
 "c_quay_zander": ["The storm's right on us.", "Stay close, Konrad."],
}
def dlg(d):
    for r in d["dialogue"]:
        if r["id"] in LINES:
            assert len(r["pages"]) == 1
            r["pages"][0]["lines"] = LINES[r["id"]]
rw("data/dialogue/all.json", dlg)

def scenes(d):
    for s in d["scenes"]:
        if s["id"] in ("s0_carpark", "s0_quay"):
            s["intro"] = True
        if s["id"] == "s0_carpark":
            c = s["commands"]
            assert c[2] == {"cmd": "wait", "steps": 90}
            c[2]["steps"] = HOLD["engine_run"]
            # door open, door shut, then the engine: the keys come after the doors
            i = max(k for k, x in enumerate(c) if x.get("id") == "door_hatch")
            if c[i + 1].get("id") != "car_engine_loop":
                return
            c[i + 1:i + 1] = [{"cmd": "wait", "steps": 24}, {"cmd": "sfx", "id": "door_hatch"}, {"cmd": "wait", "steps": 20}]
            for x in c:
                if x["cmd"] == "say":
                    x["hold"] = HOLD["say"].get(x["id"], x.get("hold", 0))
        if s["id"] == "s0_quay":
            for x in s["commands"]:
                if x["cmd"] == "say":
                    x["hold"] = HOLD["say"].get(x["id"], x.get("hold", 0))
HOLD = {"engine_run": 60, "say": {}}
import sys
if len(sys.argv) > 1:
    _cli = json.loads(sys.argv[1])
    HOLD["engine_run"] = _cli.get("engine_run", HOLD["engine_run"])
    HOLD["say"].update(_cli.get("say", {}))
rw("data/scenes/all.json", scenes)

def schema(d):
    props = d["$defs"]["scene"]["properties"]
    props["intro"] = {"type": "boolean", "description": "Card INTRO-SKIP. Part of the opening chain: one press of menu or cancel skips this scene and every intro scene after it, fast forwarding its commands so flags and actors are still set. Never set on a scene with a battle, talk or credits command."}
rw("data/schemas/cutscenes.schema.json", schema)

def crawl(d):
    d["beats"] = [
      ["THE GODS NEVER DIED.", "THEY WERE PUT IN STORAGE.", "NOBODY CAME BACK FOR THEM."],
      ["WE FORGOT THEM. THE VEIL", "BETWEEN THEIR WORLD AND OURS", "IS COMING APART AT THE SEAMS.", "NOBODY HAS FILED A REPORT."],
      ["TODAY, A SCIENTIST, A STUDENT,", "A SAILOR AND A CEO FORGET", "WHO THEY ARE. WELCOME BACK."],
      ["THIS AFTERNOON, A MAN DRIVES", "THE BOY HE RAISED SOUTH.", "THE SNACKS ARE NOT FOR YOU."],
      ["ENTROPY IS SPEEDING UP.", "THE QUEUE IS NOT."],
      ["SOUTHAMPTON. OCTOBER.", "TEN PAST FOUR.", "RAIN, OBVIOUSLY."],
    ]
    d["_note"] = "PP-VOICE-1, revised 2026-11-29 (INTRO-SKIP). Six beats, 32 columns maximum, capital letters. Skip: START (TAB) or ESC or X after half a second."
rw("data/intro_text.json", crawl)
