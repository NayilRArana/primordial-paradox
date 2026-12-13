"""Contact sheet of every overworld sprite sheet at 4x with labels. python tools/ow_contact_sheet.py <out.png>"""
import sys, glob, os
from PIL import Image, ImageDraw
ART = "game/datafiles/art/"
names = ["zander_ow_v2","konrad_ow_v2","hadrian_ow_v2","sailor_ow_v2","uriel_ow_v2","percy_ow_v2","percy_ow_r3","police_ow_v1","ped_ow_v1","kronos_ow24","ouranos_ow24","percy_ow24","percy_man_1_ow24","percy_man_2_ow24","percy_man_3_ow24","zeus_ow_walk8","save_star_ow"]
S = 4
rows = []
for n in names:
    p = ART + n + ".png"
    if os.path.exists(p): rows.append((n, Image.open(p).convert("RGBA")))
W = max(im.width for _, im in rows) * S + 190
H = sum(im.height * S + 12 for _, im in rows) + 8
sheet = Image.new("RGBA", (W, H), (60, 60, 70, 255)); d = ImageDraw.Draw(sheet); y = 4
for n, im in rows:
    d.text((4, y + im.height * S // 2 - 5), n, fill=(255, 255, 255, 255))
    sheet.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (180, y)); y += im.height * S + 12
sheet.convert("RGB").save(sys.argv[1]); print(sys.argv[1], sheet.size)
