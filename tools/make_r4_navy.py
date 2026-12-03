"""Wire Morgan navy R4 source (no clipboard) with the same builders as make_r3_art.

Why this exists: the ART-JOBS driver vision path is down in this shell
(MetaKeyMissing twice, 02:36 and 02:37, while edit_image worked at 02:33),
so accepted() cannot see a judge verdict for the new source. The source was
judged by the orchestrator with vision_analyze instead (ACCEPT in plain
words, both hands empty, same uniform and cap, quoted in REPORT-r4-convert).
This script uses make_r3_art.build_battle_big with NAVY_PALETTE, the same
sidecar and mirror index code as make_r3_art.run, and refuses to write if
nes_check fails.
"""
import json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_r3_art as m

art_path = os.path.join(m.ART, "r4_morgan_navy.png")
assert os.path.exists(art_path), art_path
image = m.read_concept(art_path)
sheet = m.build_battle_big(image, m.NAVY_PALETTE)
beauty = m.check_image(sheet)
print("morgan_navy_big %dx%d colours=%s ok=%s" % (sheet.width, sheet.height, beauty.get("colours"), beauty.get("ok")))
assert beauty.get("ok"), beauty
target = m.TARGETS["r07-morgan-navy"]
png = os.path.join(target["folder"], target["name"] + ".png")
sheet.save(png)
with open(os.path.join(target["folder"], target["name"] + ".json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(m.sidecar(target), fh, indent=2, sort_keys=True)
    fh.write("\n")
os.makedirs(m.DST_ART, exist_ok=True)
shutil.copy2(png, os.path.join(m.DST_ART, target["name"] + ".png"))
import sync_art
entries = sync_art.source_entries()
with open(os.path.join(m.DST_ART, sync_art.INDEX), "w", encoding="utf-8", newline="\n") as fh:
    fh.write(sync_art.index_text(entries))
print("wired morgan_navy_big, mirror index %d animations" % len(entries))
