r"""Retry loop for the four army battle concepts (Phase N item 3). Meta image answered 503 on 2026-12-13. Run ONLY through
guard\bg_run.py. One probe call (one id, one image) every 15 minutes, at most 12 probes; on the first success it runs the full concept step for the
four ids (ped_sprites_gen.cmd_concepts skips images that already exist) and exits 0. Exit 2 after 12 failed probes. Log: D:\Remote-Inbox\army_concepts.log."""
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("PP_AI_MODE", "live")
import ped_sprites_gen as g  # noqa: E402
import meta_client  # noqa: E402

LOG = Path("D:/Remote-Inbox/army_concepts.log")
IDS = ["police_army_squad", "police_army_sniper", "police_army_car", "police_army_tank"]
PROBES, GAP = 12, 900


def say(t):
    line = time.strftime("%H:%M:%S ") + t
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as h:
        h.write(line + "\n")


def main():
    g.GEN.mkdir(parents=True, exist_ok=True)
    for n in range(1, PROBES + 1):
        target = next(((i, k) for i in IDS for k in range(g.N) if not (g.GEN / ("%s_c%d.png" % (i, k))).exists()), None)
        if target is None:
            say("all army concepts already exist")
            return 0
        pid, k = target
        out = g.GEN / ("%s_c%d.png" % (pid, k))
        try:
            meta_client.generate_image(g.prompt_for(pid), size="1024x1024", out_path=str(out))
            if out.exists() and out.stat().st_size > 1000:
                say("probe %d OK (%s c%d); running the full concept step" % (n, pid, k))
                for r in map(g.one_concept, [(i, j) for i in IDS for j in range(g.N)]):
                    say("concept %s c%d %s" % r[:3])
                missing = [i for i in IDS for j in range(g.N) if not (g.GEN / ("%s_c%d.png" % (i, j))).exists()]
                say("DONE; missing concepts: %s" % (missing or "none"))
                return 0
        except Exception as e:  # noqa: BLE001
            say("probe %d failed: %s" % (n, str(e).replace("\n", " ")[:110]))
        if n < PROBES:
            for _ in range(GAP // 300):
                time.sleep(300)
                say("waiting (probe %d of %d done)" % (n, PROBES))
    say("GAVE UP after %d probes" % PROBES)
    return 2


if __name__ == "__main__":
    sys.exit(main())
