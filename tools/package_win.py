"""Package the native playtest zip: python tools/package_win.py <label>. Mirrors the previous zip's file list."""
import os, sys, zipfile, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "PrimordialParadox")
RUNNER = r"C:\ProgramData\GameMakerStudio2-LTS2026\Cache\runtimes\runtime-2026.0.0.23\windows\x64\Runner.exe"
DEST = r"D:\Remote-Inbox\pp-win"
label = sys.argv[1]
prev = sorted(glob.glob(os.path.join(DEST, "PrimordialParadox-*-win.zip")), key=os.path.getmtime)[-1]
names = [i.filename for i in zipfile.ZipFile(prev).infolist() if not i.filename.endswith("/")]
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
