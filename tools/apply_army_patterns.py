"""Phase O 2026-12-13: write ONLY the army bullet sheets and the two Soldier Squad patterns (Fire At Will, Grenade Out) from
tools/make_army.py, leaving the army battle sheets, enemies and the rest of the data alone (make_army.main would rewrite
the battle sheets, which belong to the Meta image pipeline). Then re-run tools/fix_threat.py. Idempotent."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_army as ma  # noqa: E402

P = ROOT / "data" / "patterns" / "all.json"


def main():
    ma.write_bullets()
    raw = P.read_bytes().decode("utf8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    doc = json.loads(raw)
    new = ma.patterns()
    want = ("army_squad_volley", "army_squad_grenades")
    rows = {pid: new[pid] for pid in want}
    doc["patterns"] = [rows.get(p["id"], p) for p in doc["patterns"]]
    out = json.dumps(doc, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
    P.write_bytes((out.replace("\n", nl) if nl == "\r\n" else out).encode("utf8"))
    print("army patterns written:", ", ".join(want))


if __name__ == "__main__":
    main()
