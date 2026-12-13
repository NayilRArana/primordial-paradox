"""Real run proof for the save path fix (2026-12-12): the freshly built exe, a private LOCALAPPDATA, no real save touched.

Run 1 (seed) puts a valid save in the old nested folder and launches: the title scan must migrate it (log line
"found in an older folder") and CONTINUE must accept it. Run 2 relaunches with nothing seeded in the normal folder: the
copy made by run 1 must be read at the normal path (log "save read and accepted") with no migration line.
Both windows are closed by this script. Usage: python tools/_save_roundtrip_proof.py [--wait N]
"""
import json, os, subprocess, sys, tempfile, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pp_launch  # noqa: E402
OUT = os.path.join(ROOT, "output", "PrimordialParadox")
EXE = r"C:\ProgramData\GameMakerStudio2-LTS2026\Cache\runtimes\runtime-2026.0.0.23\windows\x64\Runner.exe"
WIN = os.path.join(OUT, "PrimordialParadox.win")
DOC = {"format": 1, "game_version": "0.1.0-slice", "saved_at": "2026-12-12 19:21:00", "play_seconds": 120,
       "map": "southampton_town_quay", "spawn": "start", "x": 2, "y": 7, "hp": 20, "max_hp": 20, "powers": [], "items": [],
       "flags": {"percy_spared": True, "percy_resolved": True, "percy_recruited": True, "deck_rat_killed": True},
       "counters": {"bosses_killed": 0, "bosses_spared": 1, "regulars_killed": 1, "regulars_spared": 0},
       "seen_scenes": [], "music": "", "gold": 0, "fight_exits": [{"id": "deck_rat", "exit": 0, "round": 2}]}
NEST = "AppData/Local/PrimordialParadox/"


def run(tag, la, secs, stop, extra=None):
    log = os.path.join(la, "run_%s.log" % tag)
    with open(log, "w", encoding="utf-8", errors="replace") as fh:
        p = subprocess.Popen([EXE, "-game", WIN], cwd=OUT, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
                             env=pp_launch.game_env(extra=dict({"LOCALAPPDATA": la}, **(extra or {}))))
        t = time.time()
        while time.time() - t < secs and p.poll() is None:
            time.sleep(1)
            if any(s in open(log, errors="replace").read() for s in stop):
                time.sleep(2)
                break
        p.terminate()
        try: p.wait(timeout=8)
        except Exception: p.kill()
    return open(log, errors="replace").read().splitlines()


def main():
    if not pp_launch.Policy().gate("save roundtrip proof"):
        print("REFUSED by the idle gate"); return 2
    la = tempfile.mkdtemp(prefix="pp_proof_")
    root = os.path.join(la, "PrimordialParadox")
    d = os.path.join(root, *(NEST + "AppData/Local/PrimordialParadox/default").split("/"))  # the doubly nested laptop folder
    os.makedirs(d)
    body = json.dumps(DOC, separators=(",", ":")).encode()
    with open(os.path.join(d, "pp_save_01.json"), "wb") as f:
        f.write(len(body).to_bytes(4, "little") + body + b"\0")
    r = {}
    for tag in ("1_migrate", "2_relaunch"):
        lines = run(tag, la, 60, ["save read and accepted", "save problem", "older folder", "refused"])
        r[tag] = lines
        print(tag, *[l for l in lines if "PP: save" in l or "save" in l.lower()][:12], sep="\n  ")
    normal = os.path.join(root, "default", "pp_save_01.json")
    before = os.path.getmtime(normal)
    lines = run("3_continue_autosave", la, 70, ["autosave written", "save written", "SAVE REPAIR"], {"PP_LOAD_SLOT": "1"})
    print("3_continue", *[l for l in lines if "PP:" in l and "audio" not in l][:25], sep=chr(10) + "  ")
    print("slot rewritten by the game:", os.path.getmtime(normal) > before)
    rl = os.path.join(root, "pp_save_reject.log")
    print("reject log:", open(rl).read() if os.path.isfile(rl) else "none (no repair, no refusal)")
    print("copied into the normal folder:", os.path.isfile(normal), "| temp dir:", la)
    for dp, dn, fn in os.walk(la):
        for f in fn:
            if f.endswith((".json", ".log", ".bak")) and not f.startswith("run_"): print("  file:", os.path.relpath(os.path.join(dp, f), la))
    return 0

sys.exit(main())
