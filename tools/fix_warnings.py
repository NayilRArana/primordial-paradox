"""Phase O 2026-12-13: repairs for the faults tools/audit_warnings.py found in data/patterns/all.json. Idempotent.
- police_spotlight and police_inspector_finale: their size 8 column bullets spawned at y 38, fully above the arena (top 70), so the
  engine's 12 step outside cull removed them before they ever entered; the column warned a bullet that was never seen. Spawn at
  y 62 (the box top minus the size) so they arrive in the lit column.
- percy_wall: the whirlpool ring tell at 530 warns frames that only exist from band 1; the tell gets the same min_band.
Run: python tools/fix_warnings.py   (then copy data/patterns/all.json to game/datafiles/patterns/)"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT / "data/patterns/all.json"


def main():
    raw = P.read_text(encoding="utf-8")
    doc = json.loads(raw)
    changed = 0
    for p in doc["patterns"]:
        if p["id"] in ("police_spotlight", "police_inspector_finale"):
            for f in p["frames"]:
                if f["size"] == 8 and f["origin"].get("y") == 38:
                    f["origin"]["y"] = 62
                    changed += 1
        if p["id"] == "percy_wall":
            for fx in p["fx"]:
                if fx["kind"] == "ring" and fx["at"] == 530 and "min_band" not in fx:
                    fx["min_band"] = 1
                    changed += 1
    if changed:
        P.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("fix_warnings changed", changed)


if __name__ == "__main__":
    main()
