from PIL import Image
import os

base = "D:/AI Agent Automations/Shared/projects/primordial-paradox"
for name in ["morgan", "uriel"]:
    for sub in ["game/datafiles/art", "game/sprites_src/chars"]:
        path = os.path.join(base, sub, "spr_pp_portrait_%s.png" % name)
        try:
            im = Image.open(path)
            print("%s @ %s: size=%s mode=%s bands=%s filesize=%d" % (name, sub, im.size, im.mode, im.getbands(), os.path.getsize(path)))
        except Exception as e:
            print("%s @ %s: ERR %s" % (name, sub, e))
