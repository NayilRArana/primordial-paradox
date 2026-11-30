"""Meta generated 48x48 dialogue busts for Morgan and Uriel, matching Percy/Konrad/Zander.

Method (reverse engineered from the existing PNGs): photographic bust, background cut away to
transparent, scaled into the 46x46 interior, snapped to the NES palette, kept to 4 colours,
1px frame baked into the PNG border in a palette colour. Uses tools/sprite_pipe.py quantise and
matte so the palette rules are the same ones the validators use.
usage: python art/make_portraits_meta.py gen|build <name> [pick_index]
"""
import os, sys, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from PIL import Image, ImageEnhance, ImageOps
import sprite_pipe, meta_client

WORK = os.path.join(ROOT, "art", "_portrait_meta")
STYLE = ("Photographic head and shoulders portrait bust, front facing, head centred and filling most of the frame, "
         "shoulders cropped at the bottom edge, dramatic side lighting, high contrast, plain flat uniform light grey "
         "background with no gradient, no text, no border. ")
SUBJ = {
 "morgan": "A Royal Navy captain in his fifties: peaked cap with gold badge, dark navy double breasted jacket with "
           "four gold sleeve stripes and gold epaulettes, white shirt and black tie, weathered stern face, grey flecked beard.",
 "uriel": "An elderly frail man in his eighties: thinning grey hair, round glasses, kindly worried face, "
          "knitted grey cardigan over a collared shirt.",
}
FRAME = {"morgan": (240, 208, 176), "uriel": (248, 216, 248)}
FRAME_RGBA = None

def gen(name, n=4):
    os.makedirs(WORK, exist_ok=True)
    for i in range(n):
        out = os.path.join(WORK, "%s_%d.png" % (name, i))
        if os.path.exists(out):
            continue
        meta_client.generate_image(STYLE + SUBJ[name], size="1024x1024", out_path=out)
        print("wrote", out)

RAMP = {
 "morgan": [(0, 0, 0), (80, 48, 0), (120, 120, 120), (240, 208, 176)],
 "uriel": [(80, 48, 0), (120, 120, 120), (188, 188, 188), (248, 216, 248)],
}

GAMMA = {"morgan": 1.3, "uriel": 1.0}

def _bg_mask(im, step=7, seed_tol=40):
    """Subject mask by flood fill from the border; neighbour step tolerance handles the grey gradient backdrop."""
    import numpy as np
    from collections import deque
    a = np.asarray(im.convert("RGB").resize((256, 256), Image.LANCZOS)).astype(int)
    h, w, _ = a.shape
    bg = np.zeros((h, w), bool); dq = deque()
    for x in range(w):
        for y in (0, h - 1): bg[y, x] = True; dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1): bg[y, x] = True; dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and abs(a[ny, nx] - a[y, x]).sum() <= step:
                bg[ny, nx] = True; dq.append((ny, nx))
    m = Image.fromarray(((~bg) * 255).astype("uint8"), "L")
    from PIL import ImageFilter
    m = m.filter(ImageFilter.MedianFilter(5)).resize(im.size, Image.LANCZOS)
    return m.point(lambda v: 255 if v > 127 else 0)

def build_one(src, frame, name="morgan", boost=1.1):
    im = Image.open(src).convert("RGBA")
    mask = _bg_mask(im)
    fitted = sprite_pipe.fit_frame(im, (46, 46), mask)
    g = ImageOps.equalize(fitted.convert("L"), mask=fitted.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
    g = g.point(lambda v: int(255 * (v / 255.0) ** GAMMA[name])).convert("L")
    g = ImageEnhance.Contrast(g).enhance(boost).convert("RGB")
    pal = RAMP[name]
    pim = Image.new("P", (1, 1)); flat = []
    for c in pal: flat += list(c)
    pim.putpalette(flat + list(pal[0]) * (256 - len(pal)))
    q = g.quantize(palette=pim, dither=Image.FLOYDSTEINBERG).convert("RGB")
    qa = q.convert("RGBA"); qa.putalpha(fitted.getchannel("A").point(lambda v: 255 if v >= 128 else 0))
    out = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    out.alpha_composite(qa, (1, 1))
    px = out.load()
    for k in range(48):
        for xy in ((k, 0), (k, 47), (0, k), (47, k)):
            px[xy] = frame + (255,)
    return out

def build(name, pick=None):
    frame = FRAME[name]
    ims = []
    for i in range(4):
        p = os.path.join(WORK, "%s_%d.png" % (name, i))
        if os.path.exists(p):
            o = build_one(p, frame, name); o.save(os.path.join(WORK, "%s_%d_48.png" % (name, i))); ims.append(o)
    sheet = Image.new("RGBA", (len(ims) * 392, 384), (40, 40, 60, 255))
    for i, o in enumerate(ims):
        sheet.alpha_composite(o.resize((384, 384), 0), (i * 392, 0))
    sheet.save(os.path.join(WORK, "%s_cands8x.png" % name))
    return ims

if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "gen":
        gen(name)
    elif cmd == "build":
        build(name)
    elif cmd == "install":
        pick = int(sys.argv[3])
        o = Image.open(os.path.join(WORK, "%s_%d_48.png" % (name, pick)))
        for d in ("game/datafiles/art", "game/sprites_src/chars", "output/PrimordialParadox/art"):
            t = os.path.join(ROOT, d, "spr_pp_portrait_%s.png" % name)
            bak = t + ".bak-20261128-cartoon"
            if os.path.exists(t) and not os.path.exists(bak):
                import shutil; shutil.copy2(t, bak)
            o.save(t)
            print("installed", t)
