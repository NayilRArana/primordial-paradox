import sys; sys.path.insert(0, "D:/AI Agent Automations/Shared/projects/primordial-paradox/art")
from morgan_loop import *
P3 = ("Photographic head and shoulders bust, front facing, face large and centred filling the frame, shoulders cropped at the bottom edge, "
 "strong hard side lighting, plain flat dark charcoal background, no text. A Royal Navy Captain: black peaked cap with a white cap band and a large gold badge, "
 "dark navy jacket with gold epaulettes, tanned weathered stern face with deep lines, a thick full DARK BROWN beard streaked with grey, clearly darker than the skin, covering jaw and chin, dark eyebrows. ")
res = []
for i in range(4):
    o = W + "m3_%d.png" % i
    if not os.path.exists(o): meta_client.generate_image(P3, out_path=o)
    r = render(o, ramp="r5", gamma=1.6, boost=1.2, dither=False); r.save(W + "m3_%d_48.png" % i)
    res.append((judge("m3_%d" % i, r, 3, "regen dark beard, r5 g1.6 nodither")[0], i))
print(sorted(res, reverse=True))
