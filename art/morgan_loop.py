"""Ember art director loop for the Morgan portrait. Logs every Ember call to art/_portrait_meta/ember_log.md."""
import os, sys, json, importlib
ROOT = "D:/AI Agent Automations/Shared/projects/primordial-paradox"
os.chdir(ROOT); sys.path.insert(0, ROOT + "/art"); sys.path.insert(0, ROOT + "/tools")
from PIL import Image, ImageOps, ImageEnhance
import make_portraits_meta as M, meta_client, sprite_pipe
W = ROOT + "/art/_portrait_meta/"
LOG = W + "ember_log.md"
A = ROOT + "/game/datafiles/art/spr_pp_portrait_"
RAMPS = {
 "r4": [(0,0,0),(120,120,120),(188,188,188),(240,208,176)],
 "r4b": [(0,0,0),(80,48,0),(188,188,188),(240,208,176)],
 "r5": [(0,0,0),(80,48,0),(120,120,120),(188,188,188),(240,208,176)],
}
def render(src, ramp="r5", gamma=1.2, boost=1.15, dither=True, equalize=True, size=46):
    im = Image.open(src).convert("RGBA")
    mask = M._bg_mask(im)
    f = sprite_pipe.fit_frame(im, (size, size), mask)
    a = f.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    g = f.convert("L")
    g = ImageOps.equalize(g, mask=a) if equalize else ImageOps.autocontrast(g, cutoff=2)
    g = g.point(lambda v: int(255 * (v / 255.0) ** gamma))
    g = ImageEnhance.Contrast(g).enhance(boost).convert("RGB")
    pal = RAMPS[ramp]; flat = []
    for c in pal: flat += list(c)
    pim = Image.new("P", (1, 1)); pim.putpalette(flat + list(pal[0]) * (256 - len(pal)))
    q = g.quantize(palette=pim, dither=Image.FLOYDSTEINBERG if dither else Image.NONE).convert("RGBA")
    q.putalpha(a)
    out = Image.new("RGBA", (48, 48), (0, 0, 0, 0)); out.alpha_composite(q, ((48 - size) // 2, (48 - size) // 2))
    px = out.load(); fr = (240, 208, 176, 255)
    for k in range(48):
        for xy in ((k,0),(k,47),(0,k),(47,k)): px[xy] = fr
    return out
def sheet(cand, path):
    sh = Image.new("RGBA", (4 * 300, 296), (40, 40, 60, 255))
    for i, n in enumerate(["percy", "konrad", "zander"]):
        sh.alpha_composite(Image.open(A + n + ".png").convert("RGBA").resize((288, 288), 0), (i * 300 + 4, 4))
    sh.alpha_composite(cand.resize((288, 288), 0), (904, 4)); sh.save(path)
PROMPT = ("Left three images are the style references (Percy, Konrad, Zander). The fourth image on the right is the candidate Morgan, "
 "a Royal Navy Captain, 48x48 pixels shown at 6x. Score the candidate only. Reply with JSON only: "
 '{"beard_visible":0-10,"cap_readable":0-10,"face_contrast":0-10,"style_match":0-10,"fixes":"concrete fixes"}.')
n_calls = 0
def judge(tag, cand, rnd, note):
    global n_calls
    p = W + "judge_%s.png" % tag; sheet(cand, p)
    txt = meta_client.vision(PROMPT, p); n_calls += 1
    try: s = meta_client.parse_json(txt)
    except Exception: s = {"raw": txt[:400]}
    tot = sum(s.get(k, 0) for k in ("beard_visible","cap_readable","face_contrast","style_match")) if "beard_visible" in s else -1
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("## round %s candidate %s (%s)\nscores: %s total %s\n\n" % (rnd, tag, note, json.dumps(s), tot))
    print(tag, tot, s.get("fixes", "")[:200]); return tot, s
BASE = ("Photographic head and shoulders bust, front facing, head centred filling the frame, shoulders cropped at the bottom edge, "
 "strong hard side lighting from the left giving deep shadow on half the face, high contrast, plain flat dark charcoal background, no text. "
 "A Royal Navy Captain in his late fifties: peaked cap with a large gold badge, dark navy jacket with gold epaulettes, white shirt and tie, "
 "weathered stern face with deep lines, a thick full grey flecked beard clearly visible covering the jaw and chin. ")
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "gen":
        for i in range(8):
            o = W + "m2_%d.png" % i
            if not os.path.exists(o): meta_client.generate_image(BASE + ["", "Beard long and bushy white and grey. ", "Slightly three quarter view. ", "Rugged sea weathered skin. "][i % 4], out_path=o)
    if cmd == "score":
        res = []
        for i in range(8):
            r = render(W + "m2_%d.png" % i); r.save(W + "m2_%d_48.png" % i)
            res.append((judge("m2_%d" % i, r, 1, "ramp r5 g1.2")[0], i))
        print(sorted(res, reverse=True))
