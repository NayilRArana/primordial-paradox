"""Father Nigmas demo, engine edition: bar sheet in, 180 s audio and video out.

Reads bar-sheet.json (read from the captured frames) and:

1. Builds one score (melody, chords, bass, drums) from the sheet, chapter by
   chapter, and renders every chapter with engines.music.render_style using the
   style named on the sheet for that chapter. The chapter WAVs are laid on a
   180 s, 44100 Hz stereo master, the same order the sheet gives.
2. Draws the two figures on paper, runs the engines.art pipeline on them
   (lines, concept, sprites, animation, video) and uses the sprite sheets the
   art engine returns for Father Nigmas and the challenger in the fight scene.
3. Draws 5400 frames (1280x720, 30 fps): game view with HUD, attack card and
   prompt, and the captured right sidebar (STYLE, SECTION, TUNE, Bar N of 90,
   key and beats, Chords in this bar, NEXT STYLE at m:ss, progress bar).
4. Encodes out/father_nigmas_engine_demo.mp4 and writes out/engine_plan.json.

Run from anywhere:  python3 make_father_nigmas_engine.py [--audio-only]
Deterministic: no random numbers, no network, tier 0 only.
"""

import json
import math
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ALIGNERR = os.path.dirname(HERE)
VM = os.path.join(ALIGNERR, "vm-rebuild")
if VM not in sys.path:
    sys.path.insert(0, VM)

from engines import music as emusic  # noqa: E402

OUT = os.path.join(HERE, "out")
ENGINE_DIR = os.path.join(OUT, "engine")
ART_SRC = os.path.join(OUT, "art_src")
ART_BOSS = os.path.join(OUT, "art_boss")
ART_HERO = os.path.join(OUT, "art_hero")
WAV_PATH = os.path.join(OUT, "father_nigmas_engine_mix.wav")
MP4_PATH = os.path.join(OUT, "father_nigmas_engine_demo.mp4")
PLAN_PATH = os.path.join(OUT, "engine_plan.json")
SHEET_PATH = os.path.join(HERE, "bar-sheet.json")

SR = 44100
FPS = 30
W, H = 1280, 720
SIDEBAR_X = 800
BAR_S = 2.0
BPM = 120.0

STYLE_KEY = {
    "Plain NES (2A03)": "2a03",
    "Konami VRC7": "vrc7",
    "Konami VRC6": "vrc6",
    "Nintendo MMC5": "mmc5",
    "Sunsoft 5B": "s5b",
    "Sega Genesis, Sonic manner": "genesis",
    "Castlevania manner": "castlevania",
    "NES steel band": "2a03",
    "Famicom Disk System": "fds",
    "Namco 163": "n163",
    "SNES, Final Fantasy 6 manner": "snes_ff6",
    "Nintendo 64, Mario 64 manner": "n64",
    "Mega Man manner": "mm",
    "SNES, Mega Man X manner": "snes_mmx",
}

# ---------------------------------------------------------------------------
# Score: phrases and chords (G sharp minor degrees; transpose for F minor and
# C sharp minor sections)
# ---------------------------------------------------------------------------

SCALE7 = [0, 2, 3, 5, 7, 8, 10]


def deg(d):
    return 68 + SCALE7[d % 7] + 12 * (d // 7)


def _ph(rows):
    return [[None if x is None else deg(x) for x in row] for row in rows]


PHRASES = {
    "carol": _ph([
        [0, 0, 0, -2, 0, 0, 0, -2],
        [0, 0, 0, -2, 0, 0, 0, -2],
        [0, 0, 0, -2, 0, 0, 0, -2],
        [-1, -1, -1, -3, 0, 0, 0, 0],
    ]),
    "breeze": _ph([
        [2, 3, 4, 4, 3, 2, 0, 2],
        [5, 4, 3, 2, 3, 4, 3, 2],
        [3, 2, 0, 0, 2, 3, 4, 3],
        [2, 0, -1, -1, 0, 0, 0, 0],
    ]),
    "what_child": _ph([
        [0, 0, 2, 3, 4, 4, 4, 3],
        [2, 0, 0, -1, 0, -1, -1, 0],
        [0, 0, 2, 3, 4, 4, 4, 5],
        [6, 5, 2, 0, 0, 0, 0, 0],
        [0, 0, 2, 3, 4, 4, 4, 3],
        [2, 0, 0, -1, 0, -1, -1, 0],
        [0, 0, 2, 3, 4, 4, 4, 5],
        [6, 5, 2, 0, 2, 0, 0, 0],
    ]),
    "miss_lady_verse": _ph([
        [0, 2, 3, 2, 0, 2, 3, 4],
        [3, 2, 0, 0, 2, 3, 4, 3],
        [1, 2, 3, 4, 5, 4, 3, 2],
        [0, 0, 2, 0, 2, 0, 0, 0],
    ]),
    "miss_lady_chorus": _ph([
        [4, 4, 3, 4, 5, 4, 3, 2],
        [3, 3, 2, 3, 4, 3, 2, 0],
        [4, 4, 3, 4, 5, 4, 3, 2],
        [2, 3, 4, 5, 4, 3, 2, 0],
    ]),
    "god_rest": _ph([
        [0, 0, 2, 0, 3, 2, 0, 1],
        [0, 0, 2, 0, 3, 2, 0, 0],
        [2, 2, 3, 4, 5, 4, 3, 2],
        [3, 2, 1, 0, 1, 2, 3, 4],
        [0, 0, 2, 0, 3, 2, 0, 1],
        [2, 3, 4, 5, 4, 3, 2, 1],
        [0, 2, 3, 2, 1, 0, 1, 2],
        [0, 0, 2, 0, 0, 0, 0, 0],
    ]),
    "pan_solo": _ph([
        [2, 4, 5, 4, 3, 2, 0, 2],
        [4, 5, 6, 5, 4, 3, 2, 3],
        [5, 6, 7, 6, 5, 4, 3, 4],
        [2, 3, 4, 3, 2, 0, 0, 0],
    ]),
    "fugue": _ph([
        [0, 2, 3, 4, 5, 4, 3, 2],
        [2, 3, 4, 5, 4, 3, 2, 1],
        [3, 4, 5, 6, 5, 4, 3, 2],
        [0, 2, 3, 2, 0, 0, 0, 0],
    ]),
    "home": _ph([
        [0, 2, 3, 2, 0, 2, 3, 4],
        [4, 3, 2, 3, 4, 5, 4, 3],
        [2, 1, 0, 2, 3, 2, 0, 0],
        [0, 2, 3, 4, 5, 4, 3, 2],
        [0, 0, 2, 3, 2, 0, 2, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]),
}

# chord symbol -> (bass midi, chord tones midi)
CHORD_DEFS = {
    "G#m": (44, [56, 59, 63]),
    "E": (40, [52, 56, 59]),
    "B": (35, [59, 63, 66]),
    "C#m": (37, [61, 64, 68]),
    "D#7": (39, [63, 67, 70, 73]),
    "F#": (42, [54, 58, 61]),
    "D#": (39, [51, 55, 58]),
    "D#m": (39, [51, 54, 58]),
    "G#": (44, [56, 60, 63]),
    "C#": (37, [49, 53, 56]),
    "Bbm": (34, [58, 61, 65]),
    "C": (36, [48, 52, 55]),
    "Fm": (41, [53, 56, 60]),
}

KEY_TRANSPOSE = {"G sharp minor": 0, "F minor": -3, "C sharp minor": 5}

ATTACKS = [
    "WELCOME DRINK", "SORREL FLAMBE", "KNOW YOUR CUSTOMER", "SHELL COMPANY",
    "TAX NEUTRAL", "MUM'S EXTRA SHIFT", "VISITING HOURS", "BLUE IGUANAS",
    "POSTCARDS FROM HELL", "GO SLOW",
]

# Prompt cards exactly as read from the captured frames.  The title schedule is
# the per-bar majority of the OCR rows (the title switches inside the overlap bars).
_CMD = dict(
    title="Z: FLASH STEP", state="READY", gauge=1.0,
    lines=["TAP Z: FLASH, AND THUNDER", "HOLD Z: AIM, THEN LET GO"], prompt="z: FLASH STEP")
_CPARRY = dict(
    title="Z: FLASH PARRY", state="READY", gauge=1.0,
    lines=["TAP Z AS A SHOT LANDS.", "CATCH ONE: READY AGAIN!"], prompt="z: FLASH PARRY")
_CLINE = dict(
    title="Z: FLASH LINE", state="READY", gauge=1.0,
    lines=["TAP Z: FLASH, AND THUNDER", "HOLD Z: PICK A LINE, LET GO"], prompt="z: FLASH LINE")
CARDS = [_CMD, _CPARRY, _CLINE]
_CARD_SCHEDULE = [
    (1, 12, _CMD), (13, 20, _CPARRY), (21, 31, _CMD), (32, 37, _CLINE),
    (38, 57, _CMD), (58, 58, _CPARRY), (59, 60, _CLINE), (61, 74, _CMD),
    (75, 81, _CPARRY), (82, 90, _CMD),
]


def card_for_bar(n):
    for a, z, c in _CARD_SCHEDULE:
        if a <= n <= z:
            return c
    raise KeyError(n)


def attack_for_bar(b):
    return b.get("attack_card") or ATTACKS[(b["bar"] - 1) % len(ATTACKS)]

PALETTE = [
    (91, 141, 238), (228, 106, 106), (242, 177, 52), (89, 195, 106),
    (176, 124, 240), (240, 106, 168), (78, 205, 196), (255, 209, 102),
    (232, 135, 76), (106, 196, 240), (163, 217, 91), (240, 93, 94),
    (200, 162, 255), (255, 179, 71), (79, 209, 197), (143, 179, 255),
    (255, 140, 190),
]


def phrase_for(section):
    s = section.lower()
    if "fugue" in s:
        return "fugue"
    if "pan man" in s:
        return "pan_solo"
    if s.strip() == "home":
        return "home"
    if "god rest" in s:
        return "god_rest"
    if "carol of the bells" in s:
        return "carol"
    if "christmas breeze" in s:
        return "breeze"
    if "what child" in s:
        return "what_child"
    if "chorus" in s:
        return "miss_lady_chorus"
    if "verse" in s:
        return "miss_lady_verse"
    raise ValueError("no phrase for section: " + section)


def section_table(sheet):
    rows = []
    for ch in sheet["chapters"]:
        for s in ch["sections"]:
            rows.append(dict(
                chapter=ch["id"], first=s["first_bar"], last=s["last_bar"], section=s["section"],
                tune=s["tune"], tune_note=s["tune_note"], key=ch["key"], style=ch["style"],
                phrase=phrase_for(s["section"]), transpose=KEY_TRANSPOSE[ch["key"]],
            ))
    return rows


def section_of_bar(sections, n):
    for s in sections:
        if s["first"] <= n <= s["last"]:
            return s
    raise KeyError(n)


def build_notes(sheet):
    sections = section_table(sheet)
    notes = {name: [] for name in
             ("steel_pan", "organ", "bass", "kick", "snare", "hat", "bongo", "cowbell", "crash")}
    plan_bars = []
    for bar in sheet["bars"]:
        n = bar["bar"]
        t0 = (n - 1) * BAR_S
        sec = section_of_bar(sections, n)
        rows = PHRASES[sec["phrase"]]
        row = rows[(n - sec["first"]) % len(rows)]
        tr = sec["transpose"]
        for k, p in enumerate(row):
            if p is None:
                continue
            notes["steel_pan"].append(dict(start=t0 + k * 0.25, dur=0.22, pitch=p + tr, vel=0.9))
        chords = bar["chords"]
        m = len(chords)
        seg = BAR_S / m
        for j, tok in enumerate(chords):
            bass_m, tones = CHORD_DEFS[tok]
            st = t0 + j * seg
            notes["bass"].append(dict(start=st, dur=seg * 0.95, pitch=bass_m, vel=0.95))
            for q in tones:
                notes["organ"].append(dict(start=st, dur=seg * 0.88, pitch=q, vel=0.8))
        for b in range(4):
            beat = t0 + b * 0.5
            if b in (0, 2):
                notes["kick"].append(dict(start=beat, dur=0.1, pitch=None, vel=0.95))
            if b in (1, 3):
                notes["snare"].append(dict(start=beat, dur=0.1, pitch=None, vel=0.9))
            notes["hat"].append(dict(start=beat, dur=0.05, pitch=None, vel=0.7))
            notes["hat"].append(dict(start=beat + 0.25, dur=0.05, pitch=None, vel=0.5))
        for e in (0.25, 0.75, 1.25, 1.75):
            notes["bongo"].append(dict(start=t0 + e, dur=0.05, pitch=None, vel=0.6, tone=0.5))
        for e in (0.75, 1.75):
            notes["cowbell"].append(dict(start=t0 + e, dur=0.05, pitch=None, vel=0.5, tone=0.5))
        card = card_for_bar(n)
        plan_bars.append(dict(
            bar=n, chapter=sec["chapter"], style=bar["style"], engine_style=STYLE_KEY[bar["style"]],
            section=bar["section"], tune=bar["tune"], tune_note=bar["tune_note"], key=bar["key"],
            phrase=sec["phrase"], transpose=tr, chords=list(chords),
            attack=attack_for_bar(bar), card_title=card["title"], card_state=card["state"],
            next_style=bar["next_style"], next_at=bar["next_at"],
        ))
    for ch in sheet["chapters"]:
        notes["crash"].append(dict(start=ch["start_s"], dur=0.05, pitch=None, vel=0.9))
    return notes, sections, plan_bars


def chapter_bounds(ch):
    start = ch["start_s"]
    end = start + ch["bars"] * BAR_S
    return start, end


def chapter_doc(notes, ch):
    start, end = chapter_bounds(ch)
    parts = []
    for inst, ns in notes.items():
        sub = []
        for x in ns:
            if start - 1e-9 <= x["start"] < end - 1e-9:
                y = dict(x)
                y["start"] = round(x["start"] - start, 6)
                sub.append(y)
        if sub:
            parts.append(dict(instrument=inst, notes=sub))
    return dict(bpm=BPM, parts=parts)


def render_audio(sheet):
    notes, sections, plan_bars = build_notes(sheet)
    total_s = sheet["video"]["duration_s"]
    n_total = int(round(total_s * SR))
    master = np.zeros((n_total, 2), dtype=np.float64)
    chapters_info = []
    for ch in sheet["chapters"]:
        skey = STYLE_KEY[ch["style"]]
        start, end = chapter_bounds(ch)
        clen = end - start
        doc = chapter_doc(notes, ch)
        outdir = os.path.join(ENGINE_DIR, "%02d_%s" % (ch["id"], skey))
        t0 = time.time()
        emusic.render_style(skey, doc, outdir, seconds=clen)
        wavp = os.path.join(outdir, "styles", skey + ".wav")
        x, rate = emusic.read_wav(wavp)
        y = emusic.prepare_audio(x, rate)
        n = int(round(clen * SR))
        if len(y) < n:
            y = np.vstack([y, np.zeros((n - len(y), 2))])
        y = np.array(y[:n], dtype=np.float64)
        f = int(0.008 * SR)
        ramp = np.linspace(0.0, 1.0, f)
        y[:f] *= ramp[:, None]
        y[-f:] *= ramp[::-1][:, None]
        s = int(round(start * SR))
        e = min(n_total, s + n)
        master[s:e] += y[: e - s]
        rms = float(np.sqrt(np.mean(y ** 2)))
        peak = float(np.max(np.abs(y)))
        chapters_info.append(dict(
            id=ch["id"], clock=ch["clock"], style=ch["style"], engine_style=skey, first_bar=ch["first_bar"], last_bar=ch["last_bar"],
            start_s=start, end_s=end, rate=rate, rms=rms, peak=peak,
            wav=os.path.relpath(wavp, HERE).replace("\\", "/"),
            render_seconds=round(time.time() - t0, 2),
        ))
        print("  [music] chapter %2d %-32s engine %-9s bars %2d-%2d rms %.3f" % (
            ch["id"], ch["style"], skey, ch["first_bar"], ch["last_bar"], rms))
    peak = float(np.max(np.abs(master)))
    scale = 1.0
    if peak > 0.90:
        scale = 0.90 / peak
        master *= scale
    emusic.write_wav(WAV_PATH, master, SR)
    rms = float(np.sqrt(np.mean(master ** 2)))
    info = dict(
        wav=os.path.relpath(WAV_PATH, HERE).replace("\\", "/"), peak_before_scale=peak, scale=scale,
        peak_after=float(np.max(np.abs(master))), rms=rms, seconds=n_total / SR, rate=SR, channels=2,
    )
    return notes, sections, plan_bars, chapters_info, info


# ---------------------------------------------------------------------------
# Drawings for the art engine
# ---------------------------------------------------------------------------

def draw_boss_source(path):
    size = 448
    im = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(im)
    K = (0, 0, 0)
    cx = 224
    # boots
    d.ellipse([cx - 92, 392, cx - 22, 432], outline=K, width=6)
    d.ellipse([cx + 22, 392, cx + 92, 432], outline=K, width=6)
    # coat
    d.polygon([(cx - 80, 216), (cx + 80, 216), (cx + 102, 398), (cx - 102, 398)], outline=K, width=6)
    # belt
    d.rectangle([cx - 92, 318, cx + 92, 338], outline=K, width=5)
    # arms
    d.ellipse([cx - 152, 246, cx - 94, 300], outline=K, width=6)
    d.ellipse([cx + 94, 246, cx + 152, 300], outline=K, width=6)
    # sack, touching the right arm
    d.ellipse([cx + 104, 258, cx + 196, 366], outline=K, width=6)
    # head
    d.ellipse([cx - 58, 108, cx + 58, 224], outline=K, width=6)
    # eyes
    d.ellipse([cx - 32, 148, cx - 12, 168], outline=K, width=5)
    d.ellipse([cx + 12, 148, cx + 32, 168], outline=K, width=5)
    # beard, one closed shape from the cheeks to a point
    d.polygon([(cx - 56, 184), (cx + 56, 184), (cx + 20, 252), (cx, 286), (cx - 20, 252)], outline=K, width=6)
    # hat
    d.polygon([(cx - 48, 108), (cx + 48, 108), (cx + 12, 42), (cx - 12, 42)], outline=K, width=6)
    d.rectangle([cx - 72, 98, cx + 72, 118], outline=K, width=6)
    d.ellipse([cx - 16, 20, cx + 16, 52], outline=K, width=6)
    im.save(path)


def draw_hero_source(path):
    size = 448
    im = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(im)
    K = (0, 0, 0)
    cx = 224
    d.ellipse([cx - 62, 386, cx - 14, 418], outline=K, width=6)
    d.ellipse([cx + 14, 386, cx + 62, 418], outline=K, width=6)
    d.ellipse([cx - 80, 198, cx + 80, 396], outline=K, width=6)
    d.ellipse([cx - 140, 232, cx - 68, 332], outline=K, width=6)
    d.ellipse([cx + 68, 232, cx + 140, 332], outline=K, width=6)
    d.ellipse([cx - 62, 90, cx + 62, 212], outline=K, width=6)
    d.ellipse([cx - 36, 132, cx - 14, 154], outline=K, width=5)
    d.ellipse([cx + 14, 132, cx + 36, 154], outline=K, width=5)
    d.polygon([(cx, 154), (cx + 22, 178), (cx, 202), (cx - 22, 178)], outline=K, width=5)
    d.ellipse([cx - 36, 248, cx + 36, 344], outline=K, width=5)
    d.polygon([(cx - 44, 94), (cx + 44, 94), (cx, 44)], outline=K, width=6)
    im.save(path)


def run_art_pipeline(src_png, out_dir, seed, size=64):
    cmd = [sys.executable, "-m", "engines.art", "all", src_png, "--out", out_dir, "--seed", str(seed), "--size", str(size)]
    r = subprocess.run(cmd, cwd=VM, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("art engine failed: %s\n%s\n%s" % (" ".join(cmd), r.stdout[-2000:], r.stderr[-2000:]))
    return r.stdout


def prepare_art():
    os.makedirs(ART_SRC, exist_ok=True)
    boss_png = os.path.join(ART_SRC, "boss.png")
    hero_png = os.path.join(ART_SRC, "hero.png")
    draw_boss_source(boss_png)
    draw_hero_source(hero_png)
    out = {}
    for name, png, outdir, seed, scale in (
        ("boss", boss_png, ART_BOSS, 8, 3),
        ("hero", hero_png, ART_HERO, 8, 2),
    ):
        t0 = time.time()
        log = run_art_pipeline(png, outdir, seed)
        sj = json.load(open(os.path.join(outdir, "sheet.json")))
        img = Image.open(os.path.join(outdir, "sheet.png")).convert("RGBA")
        fw, fh = sj["frame_w"], sj["frame_h"]
        frames = []
        for i in range(sj["frame_count"]):
            fr = img.crop((i * fw, 0, (i + 1) * fw, fh))
            if scale != 1:
                fr = fr.resize((fw * scale, fh * scale), Image.NEAREST)
            frames.append(fr)
        out[name] = dict(frames=frames, sheet=sj, scale=scale, log=log.strip().splitlines()[-1],
                         seconds=round(time.time() - t0, 2), dir=os.path.relpath(outdir, HERE).replace("\\", "/"))
        print("  [art] %s %s" % (name, out[name]["log"]))
    return out


def art_frame(art, name, move, t_ms):
    sj = art[name]["sheet"]
    mv = sj["moves"][move]
    ms = mv["ms"]
    frames = mv["frames"]
    total = float(sum(ms))
    tt = (t_ms % total) if mv.get("loop") else min(max(t_ms, 0.0), total - 1e-6)
    acc = 0.0
    for fr, m in zip(frames, ms):
        if tt < acc + m:
            return art[name]["frames"][fr]
        acc += m
    return art[name]["frames"][frames[-1]]


# ---------------------------------------------------------------------------
# Frame drawing
# ---------------------------------------------------------------------------

def _font(size, bold=False):
    names = ("consolab.ttf", "consola.ttf") if bold else ("consola.ttf",)
    for nm in names:
        try:
            return ImageFont.truetype("C:/Windows/Fonts/" + nm, size)
        except Exception:
            continue
    return ImageFont.load_default()


F10 = _font(12)
F11 = _font(13)
F12 = _font(14)
F13 = _font(15)
F14 = _font(16)
F15 = _font(17)
F16 = _font(18)
F18 = _font(20, True)
F20 = _font(22, True)
F24 = _font(27, True)
F28 = _font(32, True)
F30 = _font(34, True)
F42 = _font(46, True)

_STARS = [((i * 197 + 53) % 790 + 5, 76 + (i * 89 + 31) % 290, i * 0.7, 1 + (i % 3)) for i in range(46)]


def make_background():
    im = Image.new("RGB", (W, H), (8, 10, 22))
    d = ImageDraw.Draw(im)
    # sky bands
    for i in range(9):
        y0 = 72 + i * 34
        d.rectangle([0, y0, 792, y0 + 34], fill=(10 + i * 3, 14 + i * 4, 34 + i * 6))
    # moon
    d.ellipse([64, 96, 152, 184], fill=(214, 218, 176))
    d.ellipse([84, 88, 170, 174], fill=(10, 14, 38))
    # sea
    d.rectangle([0, 380, 792, 472], fill=(14, 30, 58))
    for i in range(10):
        y = 388 + i * 8
        d.line([0, y, 792, y], fill=(18 + (i % 3) * 4, 38 + (i % 4) * 5, 70 + (i % 4) * 6))
    # sand
    d.rectangle([0, 472, 792, H], fill=(30, 36, 58))
    d.rectangle([0, 472, 792, 478], fill=(176, 192, 220))
    # shack on the sand at the right of the scene
    d.rectangle([596, 404, 748, 472], fill=(44, 34, 40))
    d.polygon([(584, 404), (760, 404), (704, 350), (632, 350)], fill=(150, 40, 48))
    d.rectangle([632, 350, 704, 358], fill=(60, 26, 30))
    d.rectangle([620, 418, 652, 450], fill=(240, 206, 110))
    d.line([636, 418, 636, 450], fill=(60, 40, 30), width=2)
    d.rectangle([678, 418, 710, 450], fill=(240, 206, 110))
    d.line([694, 418, 694, 450], fill=(60, 40, 30), width=2)
    # stilts
    for x in (604, 664, 724, 742):
        d.line([x, 472, x, 496], fill=(34, 28, 34), width=4)
    # palm tree at the left
    for i, y in enumerate(range(214, 500, 14)):
        x = 92 + int(14 * math.sin(i * 0.42))
        d.rectangle([x, y, x + 12, y + 14], fill=(62, 44, 34))
    for a in (-150, -110, -70, -30, 10, 50):
        rad = math.radians(a)
        for k in range(1, 12):
            px = 98 + math.cos(rad) * k * 13
            py = 208 + math.sin(rad) * k * 9 + k * k * 0.22
            d.ellipse([px - 9, py - 4, px + 9, py + 4], fill=(24, 96, 62))
    # ground dashes
    for i in range(14):
        gx = 20 + i * 58
        d.line([gx, 486, gx + 20, 520], fill=(38, 46, 74))
    return im


BG = None
ART = None
PLAN = {}
BARS = []
CHAP = []
SECTIONS = []


def init_draw(sheet, art):
    global BG, ART, BARS, CHAP
    BG = make_background()
    ART = art
    BARS = sheet["bars"]
    CHAP = sheet["chapters"]


def chapter_for_bar(n):
    for ch in CHAP:
        if ch["first_bar"] <= n <= ch["last_bar"]:
            return ch
    raise KeyError(n)


def draw_frame(t):
    n = min(90, int(t / BAR_S) + 1)
    b = BARS[n - 1]
    ch = CHAP[b["chapter"] - 1]
    ci = b["chapter"]
    col = PALETTE[(ci - 1) % len(PALETTE)]
    bar_t = t - (n - 1) * BAR_S
    card = card_for_bar(n)
    attack = attack_for_bar(b)

    im = BG.copy()
    d = ImageDraw.Draw(im)

    # stars twinkle
    for sx, sy, ph, sz in _STARS:
        tw = int(150 + 90 * math.sin(t * 2.0 + ph))
        d.rectangle([sx, sy, sx + sz, sy + sz], fill=(tw, tw, 230))

    # chapter banner at the start of a chapter
    if t - ch["start_s"] < 1.2:
        d.rectangle([120, 78, 672, 136], fill=(16, 18, 36), outline=col, width=2)
        d.text((396, 82), "STYLE  %s  (%s)" % (ch["style"], ch["clock"]), font=F18, fill=(255, 230, 140), anchor="mt")
        d.text((396, 108), b["section"], font=F14, fill=(200, 210, 230), anchor="mt")
    elif bar_t < 0.85:
        d.text((396, 170), "NEXT " + attack, font=F24, fill=(255, 176, 96), anchor="mt")

    # boss and hero sprites from the art engine
    boss_x, boss_y = 560, 292
    if bar_t < 0.28:
        boss_move = "hurt"
    elif bar_t < 0.9:
        boss_move = "windup"
    else:
        boss_move = "bob" if (n % 2 == 0) else "idle"
    bf = art_frame(ART, "boss", boss_move, (bar_t * 1000.0) if boss_move != "idle" else t * 1000.0)
    im.paste(bf, (boss_x, boss_y), bf)
    hero_x, hero_y = 150, 398
    if bar_t < 0.28:
        hero_move = "hurt" if (n % 3 == 0) else "bob"
    elif bar_t > 1.3:
        hero_move = "windup"
    else:
        hero_move = "bob"
    hf = art_frame(ART, "hero", hero_move, t * 1000.0)
    im.paste(hf, (hero_x, hero_y), hf)

    # bullets around the boss
    bcol = [(255, 120, 120), (255, 170, 70), (255, 220, 90), (140, 220, 255),
            (220, 140, 255), (255, 120, 200), (120, 255, 180), (240, 240, 160)][(ci - 1) % 8]
    ccx, ccy = boss_x + 96, boss_y + 100
    for k in range(18):
        a = k * 0.45 + t * 1.6 + ci
        r = 120 + 34 * math.sin(k * 1.7 + t * 2.4)
        x = ccx + r * math.cos(a)
        y = ccy + r * math.sin(a) * 0.62
        if 20 < x < 772 and 80 < y < 540:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=bcol)
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255))

    # attack card in the game view
    cx0, cy0, cx1, cy1 = 14, 548, 778, 708
    d.rectangle([cx0, cy0, cx1, cy1], fill=(12, 14, 26), outline=(226, 230, 240), width=2)
    d.text((cx0 + 14, cy0 + 10), card["title"], font=F20, fill=(244, 244, 250))
    scol = {"ACTIVE": (255, 222, 96), "READY": (120, 240, 160), "PARRY": (255, 140, 220)}[card["state"]]
    d.text((cx1 - 14, cy0 + 12), card["state"], font=F18, fill=scol, anchor="rt")
    gx0, gx1, gy0, gy1 = cx0 + 14, cx1 - 14, cy0 + 46, cy0 + 58
    d.rectangle([gx0, gy0, gx1, gy1], outline=(150, 158, 180), width=2)
    frac = max(0.05, min(1.0, card["gauge"] + 0.06 * math.sin(t * 2.6)))
    d.rectangle([gx0 + 2, gy0 + 2, gx0 + 2 + int((gx1 - gx0 - 4) * frac), gy1 - 2], fill=(244, 244, 250))
    for i, line in enumerate(card["lines"]):
        d.text((cx0 + 14, cy0 + 66 + i * 25), line, font=F16, fill=(232, 234, 244))

    # top HUD
    d.rectangle([0, 0, 792, 72], fill=(8, 10, 18))
    d.line([0, 72, 792, 72], fill=(58, 70, 108))
    d.text((14, 6), "HP 20/20", font=F18, fill=(240, 242, 248))
    for i in range(20):
        d.rectangle([148 + i * 15, 12, 148 + i * 15 + 10, 24], fill=(86, 220, 120))
    d.text((14, 30), "WILL 3/3", font=F15, fill=(240, 242, 248))
    for i in range(3):
        cx = 148 + i * 24
        cy = 40
        d.polygon([(cx, cy - 8), (cx + 7, cy), (cx, cy + 8), (cx - 7, cy)], fill=(255, 208, 96), outline=(120, 90, 30))
    d.text((782, 6), card["prompt"], font=F15, fill=(255, 222, 130), anchor="rt")
    d.text((782, 30), card["state"], font=F14, fill=scol, anchor="rt")
    d.text((782, 50), "TAP Z: CATCH", font=F11, fill=(140, 150, 180), anchor="rt")
    d.text((396, 50), "FATHER NIGMAS vs ANTHR WGE KUK   Hafa adai, Guam! A Belize Christmas", font=F11,
           fill=(200, 205, 222), anchor="mt")

    # right sidebar
    sx0 = SIDEBAR_X + 8
    d.rectangle([SIDEBAR_X, 0, W, H], fill=(9, 11, 20))
    d.line([SIDEBAR_X, 0, SIDEBAR_X, H], fill=(44, 54, 86))
    d.text((sx0, 24), "FATHER NIGMAS", font=F30, fill=(255, 190, 80))
    d.text((sx0, 62), "vs ANTHR WGE KUK", font=F18, fill=(80, 200, 150))
    d.text((sx0, 88), "Hafa adai, Guam! A Belize Christmas", font=F12, fill=(190, 192, 204))
    d.line([sx0, 112, W - 18, 112], fill=(40, 48, 76))

    d.text((sx0, 120), "STYLE", font=F11, fill=(110, 190, 200))
    d.text((sx0, 136), b["style"], font=F20, fill=(244, 244, 250))
    d.text((sx0, 164), b["style_instruments"], font=F13, fill=(170, 176, 192))

    d.text((sx0, 196), "SECTION", font=F11, fill=(110, 190, 200))
    d.text((sx0, 212), b["section"], font=F16, fill=(240, 242, 250))

    d.text((sx0, 246), "TUNE", font=F11, fill=(110, 190, 200))
    d.text((sx0, 262), b["tune"], font=F18, fill=(240, 242, 250))
    d.text((sx0, 288), b["tune_note"], font=F13, fill=(170, 176, 192))
    d.line([sx0, 314, W - 18, 314], fill=(40, 48, 76))

    d.text((sx0, 324), "Bar %d of 90  %s  %d beats a minute" % (n, b["key"], b["bpm"]), font=F14,
           fill=(240, 210, 130))
    d.text((sx0, 348), "Chords in this bar: " + " ".join(b["chords"]), font=F16, fill=(240, 210, 130))

    d.line([sx0, 600, W - 18, 600], fill=(40, 48, 76))
    d.text((sx0, 610), "NEXT STYLE", font=F11, fill=(110, 190, 200))
    if b["next_style"]:
        d.text((sx0, 626), "%s at %s" % (b["next_style"], b["next_at"]), font=F15, fill=(240, 242, 250))
    else:
        d.text((sx0, 626), "End of the night", font=F15, fill=(240, 242, 250))
    # progress bar
    px0, px1, py0, py1 = sx0, W - 18, 684, 692
    d.rectangle([px0, py0, px1, py1], fill=(26, 30, 48), outline=(70, 80, 110))
    frac = ((n - 1) + bar_t / BAR_S) / 90.0
    d.rectangle([px0 + 1, py0 + 1, px0 + 1 + int((px1 - px0 - 2) * frac), py1 - 1], fill=col)
    d.text((sx0, 670), "%d of 90 bars" % n, font=F10, fill=(120, 128, 156))
    return im


def encode_video(sheet, wav_path, mp4_path):
    errfile = mp4_path + ".err"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-i", wav_path, "-shortest",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
           "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
           "-map_metadata", "-1", "-movflags", "+faststart", mp4_path]
    nframes = int(round(sheet["video"]["duration_s"] * FPS))
    with open(errfile, "wb") as ef:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=ef)
        for i in range(nframes):
            img = draw_frame(i / FPS)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        p.wait()
    err = ""
    if os.path.exists(errfile):
        err = open(errfile, "r", encoding="utf-8", errors="ignore").read()
        os.remove(errfile)
    if p.returncode != 0:
        raise SystemExit("ffmpeg failed: " + err)
    return nframes


def main():
    audio_only = "--audio-only" in sys.argv[1:]
    t_start = time.time()
    sheet = json.load(open(SHEET_PATH))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ENGINE_DIR, exist_ok=True)
    print("bar-sheet: %d bars, %d chapters" % (len(sheet["bars"]), len(sheet["chapters"])))
    t0 = time.time()
    notes, sections, plan_bars, ch_info, audio_info = render_audio(sheet)
    print("audio: %s (%.1f MB) in %.1f s" % (WAV_PATH, os.path.getsize(WAV_PATH) / 1e6, time.time() - t0))
    art = prepare_art()
    init_draw(sheet, art)
    nframes = 0
    if not audio_only:
        t0 = time.time()
        nframes = encode_video(sheet, WAV_PATH, MP4_PATH)
        print("video: %s (%.1f MB), %d frames in %.1f s" % (MP4_PATH, os.path.getsize(MP4_PATH) / 1e6, nframes, time.time() - t0))
    plan = dict(
        title="Father Nigmas engine demo plan",
        built_from="bar-sheet.json",
        bar_seconds=BAR_S, bar_count=90, fps=FPS, width=W, height=H,
        music_engine="vm-rebuild/engines/music.py render_style, one chapter per style, assembled on a 180 s stereo 44.1 kHz master",
        art_engine="vm-rebuild/engines/art all (lines, concept, sprites, animation, video) on out/art_src drawings",
        audio=audio_info, chapters=ch_info, bars=plan_bars,
        art={k: dict(dir=v["dir"], frame_w=v["sheet"]["frame_w"], frame_h=v["sheet"]["frame_h"],
                     frame_count=v["sheet"]["frame_count"], colours=v["sheet"]["colours"],
                     seed=v["sheet"]["seed"], seconds=v["seconds"]) for k, v in art.items()},
        attack_names=[a["name"] for a in sheet.get("attack_cards", [])] or ATTACKS,
        cards=[dict(title=c["title"], state=c["state"], lines=c["lines"]) for c in CARDS],
        video_file=os.path.relpath(MP4_PATH, HERE).replace("\\", "/") if not audio_only else None,
        frames=nframes,
        seconds_total=round(time.time() - t_start, 1),
    )
    json.dump(plan, open(PLAN_PATH, "w"), indent=1)
    print("plan: %s (%d bytes), total %.1f s" % (PLAN_PATH, os.path.getsize(PLAN_PATH), time.time() - t_start))


if __name__ == "__main__":
    main()
