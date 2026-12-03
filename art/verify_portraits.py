from PIL import Image
import json, os, sys

palette = json.load(open("D:/AI Agent Automations/Shared/projects/primordial-paradox/data/nes_palette.json"))
usable = set(p["hex"].lower() for p in palette["entries"] if p["usable"])
print("usable colors in palette:", len(usable))

base = "D:/AI Agent Automations/Shared/projects/primordial-paradox"

for name in ["morgan", "uriel"]:
    path = os.path.join(base, "game/datafiles/art", "spr_pp_portrait_%s.png" % name)
    im = Image.open(path)
    print()
    print(name, "size:", im.size, "mode:", im.mode)
    colors = im.getcolors(maxcolors=100000)
    if colors:
        colors.sort(reverse=True)
        print("unique opaque colors:", len(colors))
        for count, rgb in colors[:12]:
            hexs = "#%02x%02x%02x" % rgb[:3]
            flag = "OK" if hexs.lower() in usable else "NOT-IN-PALETTE"
            print("   %-10s %5d %s" % (hexs, count, flag))
    else:
        print("no colors found")

    # sprites_src/chars copy
    path2 = os.path.join(base, "game/sprites_src/chars", "spr_pp_portrait_%s.png" % name)
    print("sprites_src copy exists:", os.path.exists(path2))
