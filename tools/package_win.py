"""Package the native playtest zip: python tools/package_win.py <label>. Mirrors the previous zip's file list."""
import os, sys, zipfile, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "PrimordialParadox")
RUNNER = r"C:\ProgramData\GameMakerStudio2-LTS2026\Cache\runtimes\runtime-2026.0.0.23\windows\x64\Runner.exe"
DEST = r"D:\Remote-Inbox\pp-win"
label = sys.argv[1]
prev = sorted(glob.glob(os.path.join(DEST, "PrimordialParadox-*-win.zip")), key=os.path.getmtime)[-1]
names = [i.filename for i in zipfile.ZipFile(prev).infolist() if not i.filename.endswith("/")]
# Phase I 2026-12-13 (Nayil: Mollie's battle sprite and the trident frames were missing in his build): the zip used to mirror the
# previous zip's file list ONLY, so a new art sheet or data file never shipped. Every real file the build output holds now ships too:
# anything not a backup, a log, a cache, the nested output folder, the debug file or the user's own options.
_prefix = names[0].split("/", 1)[0]
_junk_dirs = ("output/", "cache/")
_have = set(n.split("/", 1)[1] for n in names)
extras = []
for _r, _d, _f in os.walk(OUT):
    for _x in _f:
        _rel = os.path.relpath(os.path.join(_r, _x), OUT).replace("\\", "/")
        if _rel in _have or _rel.startswith(_junk_dirs) or ".bak" in _x or _x.endswith((".yydebug", ".log", ".win")) or _x == "options.ini":
            continue
        extras.append(_rel)
names = names + [_prefix + "/" + e for e in sorted(extras)]
print("extra files shipped:", ", ".join(sorted(extras)) or "none")
zp = os.path.join(DEST, f"PrimordialParadox-{label}-win.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for n in names:
        rel = n.split("/", 1)[1]
        if rel == "data.win": src = os.path.join(OUT, "PrimordialParadox.win")
        elif rel == "PrimordialParadox.exe": src = RUNNER
        elif rel == "PLAYTEST.txt":
            z.writestr(n, f"Primordial Paradox playtest build\nSource commit {label}; real compile 2026-12-12, runtime 2026.0.0.23 and its matching Runner.exe.\nIf the game closes on an error it shows the error text and writes pp_crash.log in the PrimordialParadox folder under LocalAppData.\nRun PrimordialParadox.exe. Windows may show a SmartScreen warning because the exe is unsigned: More info, Run anyway.\n")
            continue
        else: src = os.path.join(OUT, rel.replace("/", os.sep))
        z.write(src, n)
print(zp, os.path.getsize(zp), len(names))
