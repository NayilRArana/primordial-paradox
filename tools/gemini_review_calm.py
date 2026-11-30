"""One Gemini humour, cultural sensitivity and safety review of the calm world copy (PP_AI_BACKEND=gemini)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ai_client, meta_client  # noqa: E402
L = lambda r: json.loads((ROOT / r).read_text(encoding="utf-8"))  # noqa: E731
enc = {e["enemies"][0] for e in L("data/encounters/all.json")["encounters"] if e.get("pedestrian")}
dlg = {d["id"]: d.get("lines", []) for d in L("data/dialogue/all.json")["dialogue"]}
cards = {c["id"]: c["pools"] for c in L("data/talk_cards.json")["cards"] if c["id"] in enc}
txt = []
for e in sorted(enc):
    txt.append(e + " | " + " / ".join(dlg["battle_intro_" + e]) + " | " + " / ".join(cards[e]["neutral"]) + " | " + " / ".join(dlg[e + "_win_kill"]))
items = [i["name"] + ": " + i["description"] for i in L("data/items.json")["items"] if i.get("substance")]
prompt = ("Competition safety and humour review of copy for a comic British retro RPG. For each pedestrian row and each item, reply with OK or a one line fix if "
          "it is hateful, a stereotype that demeans, or a how to for drugs. Short.\nPEDESTRIANS\n" + "\n".join(txt) + "\nITEMS\n" + "\n".join(items))
print((meta_client if "--ember" in sys.argv else ai_client).chat([{"role": "user", "content": prompt}]))
