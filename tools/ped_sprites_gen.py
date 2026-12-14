"""Pedestrian battle sprites (2026-12-01). One 64x80 x 3 frame strip per pedestrian type, saved as
game/sprites_src/enemies/<id>_big.png (+ .json), the name the battle layout looks up (id + "_big").

Pipeline (every node call is logged to knowledge/polish_ember_log_sprites.md):
  concepts : Muse Image, N candidates per type from a short plain brief   -> out/sprites_gen/<id>_c<k>.png
  build    : cut the white background, palette-first quantise (kmeans in RGB, snap to data/nes_palette.json,
             outline ring, 3 colours per 8x8 tile), strip of idle0 idle1 hit   -> out/sprites_gen/<id>_c<k>_strip.png
  judge    : contact sheet per type, Muse Ember vision scores each candidate 1 to 10
  install  : copy the best candidate's strip and write the sidecar json
Usage: python -I tools/ped_sprites_gen.py concepts|build|judge|install [ids...] ; env PP_AI_MODE=live is set here."""
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "art"))
os.environ.setdefault("PP_AI_MODE", "live")
from ped_roster import ROSTER  # noqa: E402

GEN = ROOT / "out" / "sprites_gen"
LOG = ROOT / "knowledge" / "polish_ember_log_sprites.md"
DEST = ROOT / "game" / "sprites_src" / "enemies"
N = 3
W, H = 64, 80
PAL = json.loads((ROOT / "data" / "nes_palette.json").read_text(encoding="utf-8"))
USABLE = {e["index"]: e["hex"] for e in PAL["entries"] if e["usable"] and e["hex"] != "#000000"}

# Plain visual briefs (appearance only, no names). "box" = max (w, h) of the figure before the outline ring.
DESC = {
 "ped_soton_student": "posh university student in a navy blazer with a canvas tote bag on the shoulder, swept hair",
 "ped_solent_student": "cheerful young student in a red hoodie and backwards cap carrying a supermarket meal deal bag",
 "ped_chip_shop": "friendly chip shop owner in a white apron and paper hat holding a cone of chips",
 "ped_landlord": "pub landlord with a round belly in a green waistcoat, holding a big glass mug, tea towel on shoulder",
 "ped_foreman": "construction foreman in a yellow hard hat and hi-vis vest holding a mug of tea and a clipboard",
 "ped_ladder": "tradesman in orange overalls standing on a stepladder, holding a spirit level",
 "ped_saints_fan": "elderly football fan in a red and white striped scarf and flat cap, holding a flask, sighing",
 "ped_pompey_fan": "football fan in a blue shirt hiding a scarf behind his back, looking lost, holding a map",
 "ped_cruise_tourist": "cruise ship tourist in a wide sun hat and cream shirt with a camera round the neck and a lanyard",
 "ped_greggs": "customer holding a paper bakery bag with a sausage roll, blue jacket, hungry smile",
 "ped_warden": "parking warden in a dark uniform and peaked cap holding a handheld ticket machine, stern",
 "ped_gull_thief": "cheeky seagull stealing a chip, wings half open, beak open, one chip in beak",
 "ped_spoons": "cheerful man in a red polo shirt holding a big glass mug and a phone, sitting-bar regular",
 "ped_hen_do": "woman in a pink sash and glitter tiara and a L plate, laughing, party outfit",
 "ped_ferry": "ferry commuter in a long coat with a lanyard and a takeaway coffee cup, tired, with a satchel",
 "ped_wi_lady": "elderly lady in a mint cardigan and sensible hat holding a cake tin with a Victoria sponge",
 "ped_mudlark": "man in a brown wax coat and waders holding a metal detector, wellies, flat cap",
 "ped_busker": "street musician in a purple cape and feathered hat playing an acoustic guitar, dramatic pose",
 "ped_dog_walker": "dog walker in a green jacket holding a lead, with a small stocky dog in a raincoat beside them",
 "ped_sotonian": "relaxed local man in a light blue tracksuit top and cap with hands in pockets, friendly grin",
 "ped_cyclist": "cyclist in yellow lycra and a helmet standing beside a bicycle, ringing the bell",
 "ped_crane_op": "dockyard crane operator in an orange hi-vis jacket and hard hat holding a thermos flask and radio",
 "dealer": "shady man in a long brown trench coat and a flat cap, collar up, one hand inside the coat, by a bin",
 "police_pcso": "community support officer in a blue hi-vis jacket and flat cap with a chequered band, holding a notebook, earnest",
 "mollie_dunn": "young woman student in a blue bomber jacket with big over ear headphones round her neck, a university lanyard, holding a clipboard and a folded black umbrella, cheerful",
 "police_army_squad": "two British army soldiers in green camouflage uniforms and helmets standing side by side holding rifles, serious",
 "police_army_sniper": "army sniper in a leafy ghillie suit crouching with a long rifle and scope, only the face and rifle clear",
 "police_army_car": "small green armoured military car with a gun turret, big wheels and a slit window, seen from the front three quarters",
 "police_army_tank": "green army battle tank with a long gun barrel and tracks seen from the front three quarters, cartoon",
 "police_constable": "British police constable in a dark uniform and tall custodian helmet holding a truncheon, stern",
 "police_dog_unit": "police dog handler in a hi-vis vest holding a lead with a big alert german shepherd police dog beside him",
 "police_armed": "armed response officer in a black tactical vest and cap with a radio on the shoulder, holding a clipboard, serious",
 "police_riot": "riot police officer in a helmet with a visor holding a clear riot shield, padded black armour",
 "police_inspector": "detective inspector in a long grey mac and trilby hat with a magnifying glass and a notepad, suspicious frown",
 "deck_hound": "large scruffy ship deck dog with a spiked collar, growling, sailor cap",
 "deck_rat": "big cartoon ship rat with a long tail wearing a tiny sailor hat, cheeky",
 "gull": "angry seagull with wings spread and open beak, white and grey feathers",
 "bilge_slime": "green blob of bilge slime with two eyes and a dripping grin, bits of rope in it",
 "rope_knot": "living tangled rope knot with two angry eyes, coiled like a snake, frayed ends",
 "petty_officer": "ship petty officer in a navy uniform and peaked cap with a whistle and a clipboard, stern",
 "rogue_wave": "cartoon ocean wave with a face, white foam crest like teeth, blue water",
}
ORDER = ["ped_soton_student", "ped_solent_student", "ped_chip_shop", "ped_landlord", "ped_foreman", "ped_saints_fan",
         "ped_cruise_tourist", "ped_gull_thief", "ped_warden", "ped_greggs", "dealer"]
ORDER += [k for k in DESC if k not in ORDER]
BOX = {"ped_gull_thief": (50, 40), "ped_dog_walker": (50, 60), "ped_ladder": (40, 62)}
CANVAS_BG = (8, 8, 40)


def log(text):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8", newline="\n") as h:
        h.write(text.replace("\u2014", ";").replace("\u2013", "-") + "\n")


def prompt_for(pid):
    return ("%s, front view, full body, centered, simple cartoon game character, pixel art, flat colours, "
            "thick dark outline, plain white background" % DESC[pid])


# ----------------------------------------------------------------------------------------------- concepts
def one_concept(args):
    pid, k = args
    out = GEN / ("%s_c%d.png" % (pid, k))
    if out.exists() and out.stat().st_size > 1000:
        return pid, k, "exists"
    import meta_client
    p = prompt_for(pid)
    for attempt in range(3):
        try:
            meta_client.generate_image(p, size="1024x1024", out_path=str(out))
            log("## Muse Image %s:c%d (%s)\nPrompt: %s\nResult: %s\n" % (pid, k, time.strftime("%Y-%m-%d %H:%M"), p, out.name))
            return pid, k, "ok"
        except Exception as e:  # noqa: BLE001
            err = re.sub(r"\s+", " ", str(e))[:160]
            time.sleep(4 * (attempt + 1))
    log("## Muse Image %s:c%d FAILED: %s\n" % (pid, k, err))
    return pid, k, "fail " + err


def cmd_concepts(ids):
    GEN.mkdir(parents=True, exist_ok=True)
    jobs = [(p, k) for p in ids for k in range(N)]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one_concept, jobs):
            print(*r)


# ----------------------------------------------------------------------------------------------- quantise
def cut_alpha(im):
    """Flood the plain background from the border (colour distance to the border median)."""
    a = np.asarray(im.convert("RGB")).astype(int)
    h, w, _ = a.shape
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(edge, axis=0)
    near = (np.abs(a - bg).sum(axis=2) < 60)
    seen = np.zeros((h, w), bool)
    stack = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    stack = [s for s in stack if near[s]]
    for s in stack:
        seen[s] = True
    while stack:
        y, x = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and near[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                stack.append((ny, nx))
    alpha = ~seen
    # keep the largest blob plus anything big; drop specks
    from collections import deque
    lab = np.zeros((h, w), int)
    sizes = {}
    n = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if alpha[y, x] and lab[y, x] == 0:
                n += 1
                q = deque([(y, x)])
                lab[y, x] = n
                c = 0
                while q:
                    cy, cx = q.popleft()
                    c += 1
                    for dy, dx in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n
                            q.append((ny, nx))
                sizes[n] = c
    if not sizes:
        return alpha
    big = max(sizes.values())
    keep = np.zeros((h, w), bool)
    for k, v in sizes.items():
        if v >= big * 0.08:
            keep |= (lab == k)
    # grow the kept mask back over its own 1 px fringe so thin parts survive
    grown = keep.copy()
    for _ in range(2):
        g2 = grown.copy()
        g2[1:] |= grown[:-1]; g2[:-1] |= grown[1:]; g2[:, 1:] |= grown[:, :-1]; g2[:, :-1] |= grown[:, 1:]
        grown = g2
    return grown & alpha


def kmeans(px, k, iters=12):
    order = np.argsort(px.sum(axis=1))
    cent = np.array([px[order[int(i * (len(px) - 1) / (k - 1))]] for i in range(k)], float)
    for _ in range(iters):
        d = ((px[:, None, :] - cent[None]) ** 2).sum(axis=2)
        lab = d.argmin(axis=1)
        for j in range(k):
            if (lab == j).any():
                cent[j] = px[lab == j].mean(axis=0)
    return cent


def snap(rgb):
    best, bd = None, 1e9
    for i, hx in USABLE.items():
        c = np.array([int(hx[j:j + 2], 16) for j in (1, 3, 5)])
        d = ((c - rgb) ** 2 * np.array([0.3, 0.59, 0.11])).sum()
        if d < bd:
            best, bd = c, d
    return best


def enforce_tiles(a):
    for ty in range(0, H, 8):
        for tx in range(0, W, 8):
            while True:
                t = a[ty:ty + 8, tx:tx + 8]
                cnt = {}
                for y in range(8):
                    for x in range(8):
                        if t[y, x, 3]:
                            kk = tuple(int(v) for v in t[y, x, :3])
                            cnt[kk] = cnt.get(kk, 0) + 1
                if len(cnt) <= 3:
                    break
                least = min(cnt, key=cnt.get)
                near = min((c for c in cnt if c != least), key=lambda c: sum((p - q) ** 2 for p, q in zip(c, least)))
                for y in range(8):
                    for x in range(8):
                        if t[y, x, 3] and tuple(int(v) for v in t[y, x, :3]) == least:
                            t[y, x, :3] = near
    return a


def bright(rgb):
    hx = "#%02x%02x%02x" % tuple(rgb)
    inv = {h: i for i, h in USABLE.items()}
    i = inv.get(hx)
    if i is None:
        return rgb
    j = i + 16
    if j not in USABLE:
        j = 48 if 48 in USABLE else 32
    h2 = USABLE[j]
    return tuple(int(h2[x:x + 2], 16) for x in (1, 3, 5))


def sprite_frame(src, pid):
    im = Image.open(src).convert("RGB")
    im.thumbnail((512, 512), Image.LANCZOS)
    alpha = cut_alpha(im)
    ys, xs = np.where(alpha)
    if len(ys) < 500:
        raise ValueError("cut failed")
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgb = np.asarray(im).astype(float)[y0:y1, x0:x1]
    al = alpha[y0:y1, x0:x1].astype(float)
    bw, bh = BOX.get(pid, (44, 60))
    sc = min(bw / (x1 - x0), bh / (y1 - y0))
    nw, nh = max(1, round((x1 - x0) * sc)), max(1, round((y1 - y0) * sc))
    prem = Image.fromarray((rgb * al[..., None]).astype(np.uint8)).resize((nw, nh), Image.BOX)
    am = Image.fromarray((al * 255).astype(np.uint8)).resize((nw, nh), Image.BOX)
    pa = np.asarray(am).astype(float) / 255
    col = np.asarray(prem).astype(float) / np.maximum(pa[..., None], 1e-3)
    mask = pa > 0.5
    px = col[mask]
    cent = kmeans(px, 5)
    pal = []
    for c in cent:
        s = snap(c)
        if not any((s == p).all() for p in pal):
            pal.append(s)
    pal = np.array(pal)
    lab = ((col[:, :, None, :] - pal[None, None]) ** 2).sum(axis=3).argmin(axis=2)
    out = np.zeros((H, W, 4), np.uint8)
    fx = W // 2 - nw // 2
    fy = 76 - nh
    dark = pal[np.argmin(pal.sum(axis=1))]
    full = np.zeros((H, W), bool)
    full[fy:fy + nh, fx:fx + nw] = mask
    for y in range(nh):
        for x in range(nw):
            if mask[y, x]:
                out[fy + y, fx + x, :3] = pal[lab[y, x]]
                out[fy + y, fx + x, 3] = 255
    ring = np.zeros_like(full)
    ring[1:] |= full[:-1]; ring[:-1] |= full[1:]; ring[:, 1:] |= full[:, :-1]; ring[:, :-1] |= full[:, 1:]
    ring &= ~full
    for y, x in zip(*np.where(ring)):
        out[y, x, :3] = dark
        out[y, x, 3] = 255
    out = enforce_tiles(out)
    return out


def strip_from(f0):
    f1 = np.zeros_like(f0)
    f1[1:] = f0[:-1]
    hit = f0.copy()
    for y in range(H):
        for x in range(W):
            if hit[y, x, 3]:
                hit[y, x, :3] = bright(tuple(int(v) for v in hit[y, x, :3]))
    hit = enforce_tiles(hit)
    return Image.fromarray(np.concatenate([enforce_tiles(f0.copy()), enforce_tiles(f1), hit], axis=1), "RGBA")


def cmd_build(ids):
    for pid in ids:
        for k in range(N):
            src = GEN / ("%s_c%d.png" % (pid, k))
            if not src.exists():
                continue
            try:
                f0 = sprite_frame(src, pid)
                strip_from(f0).save(GEN / ("%s_c%d_strip.png" % (pid, k)))
                ncol = len({tuple(v[:3]) for v in f0.reshape(-1, 4) if v[3]})
                print(pid, k, "colours", ncol)
            except Exception as e:  # noqa: BLE001
                print(pid, k, "ERR", e)


# ----------------------------------------------------------------------------------------------- judge
def sheet_for(pid):
    cells = []
    for k in range(N):
        p = GEN / ("%s_c%d_strip.png" % (pid, k))
        if p.exists():
            cells.append((k, Image.open(p).crop((0, 0, W, H))))
    if not cells:
        return None, 0
    sheet = Image.new("RGB", (len(cells) * (W * 3 + 8), H * 3 + 18), CANVAS_BG)
    d = ImageDraw.Draw(sheet)
    for i, (k, c) in enumerate(cells):
        big = c.resize((W * 3, H * 3), Image.NEAREST)
        sheet.paste(big, (i * (W * 3 + 8), 18), big)
        d.text((i * (W * 3 + 8) + 4, 3), "ABC"[k], fill=(255, 255, 255))
    out = GEN / ("%s_sheet.png" % pid)
    sheet.save(out)
    return out, len(cells)


def one_judge(pid):
    import meta_client
    sheet, n = sheet_for(pid)
    if n == 0:
        return pid, None
    q = ("These %d candidates (A, B, C left to right) are NES style RPG enemy sprites on a dark blue battle backdrop. "
         "Target: %s. Score each 1 to 10 for how clearly it reads as that character at small size, clean silhouette, "
         "and retro look. Reply ONLY JSON like {\"A\":7,\"B\":5,\"C\":8,\"why\":\"short\"}." % (n, DESC[pid]))
    for attempt in range(3):
        try:
            txt = meta_client.vision(q, str(sheet))
            log("## Muse Ember vision %s (%s)\nPrompt: %s\nReply: %s\n" % (pid, time.strftime("%Y-%m-%d %H:%M"), q, txt.strip()[:600]))
            m = re.search(r"\{.*\}", txt, re.S)
            return pid, json.loads(m.group(0))
        except Exception as e:  # noqa: BLE001
            err = re.sub(r"\s+", " ", str(e))[:160]
            time.sleep(4 * (attempt + 1))
    log("## Muse Ember vision %s FAILED: %s\n" % (pid, err))
    return pid, None


def cmd_judge(ids):
    res = {}
    rp = GEN / "scores.json"
    if rp.exists():
        res = json.loads(rp.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(3) as ex:
        for pid, sc in ex.map(one_judge, ids):
            print(pid, sc)
            if sc:
                res[pid] = sc
    rp.write_text(json.dumps(res, indent=1), encoding="utf-8")


def cmd_install(ids):
    res = json.loads((GEN / "scores.json").read_text(encoding="utf-8"))
    chosen = json.loads((GEN / "chosen.json").read_text(encoding="utf-8")) if (GEN / "chosen.json").exists() else {}
    for pid in ids:
        sc = res.get(pid)
        k = chosen.get(pid)
        if k is None:
            if not sc:
                print(pid, "no score; skipped")
                continue
            k = max(range(N), key=lambda i: float(sc.get("ABC"[i], 0)))
        src = GEN / ("%s_c%d_strip.png" % (pid, k))
        dst = DEST / (pid + "_big.png")
        im = Image.open(src)
        im.save(dst)
        cols = sorted({tuple(v[:3]) for v in np.asarray(im).reshape(-1, 4) if v[3]})
        inv = {tuple(int(h[x:x + 2], 16) for x in (1, 3, 5)): i for i, h in USABLE.items()}
        side = {"name": pid + "_big", "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                "frame_names": ["idle0", "idle1", "hit"], "hit_frame": 2, "anchor": "bottom_centre",
                "palette_entries": sorted({inv[c] for c in cols if c in inv}), "sprite": pid,
                "note": "Pedestrian battle sprite: Muse Image concept, palette first quantised by tools/ped_sprites_gen.py, picked by Muse Ember score."}
        (DEST / (pid + "_big.json")).write_text(json.dumps(side, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(pid, "installed candidate", "ABC"[k], "colours", len(cols))


if __name__ == "__main__":
    cmd = sys.argv[1]
    ids = sys.argv[2:] or ORDER
    {"concepts": cmd_concepts, "build": cmd_build, "judge": cmd_judge, "install": cmd_install}[cmd](ids)
