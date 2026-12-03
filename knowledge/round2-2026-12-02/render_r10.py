import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
maps = json.load(open(os.path.join(ROOT, "data/maps/all.json"), encoding="utf-8"))["maps"]
outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "r10-frames")
os.makedirs(outdir, exist_ok=True)
for m in maps:
    out = os.path.join(outdir, m["id"] + ".png")
    if os.path.exists(out):
        continue
    cmd = [sys.executable, os.path.join(ROOT, "tools/render_map_shot.py"), "--map", m["id"], "--whole", "--out", out]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    print(m["id"], r.returncode, (r.stdout or r.stderr).strip()[:160])
print("done", len(os.listdir(outdir)))
