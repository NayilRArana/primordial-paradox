"""Search pedal-window tails for PP-04 fight take F and report the best score.

Read only on the tree: writes candidate midi files only under the scratch dir.
The leitmotif's five pitches 76 74 72 71 71 are untouched; only the two tail notes of
statements 1, 2 and 4 vary, and every candidate keeps them inside 71..76 so the
statement reads pedal instead of dropping to 68/69.
"""
import itertools
import sys
from pathlib import Path

ROOT = Path(r"D:\AI Agent Automations\Shared\projects\primordial-paradox")
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).parent))
import hook_score  # noqa: E402
import pedal_take  # noqa: E402

OUT = Path(r"C:\Users\naran\AppData\Local\hermes\profiles\musician\cache\scratch\variants")
OUT.mkdir(exist_ok=True)

# statement tails: ticks 3360/3600 (s1), 11040/11280 (s2), 26400/26640 (s4)
PAIRS = [(71, 72), (71, 74), (72, 71), (74, 76), (72, 74), (76, 74), (72, 76), (74, 72), (76, 72)]
results = []
for a, b, c in itertools.product(PAIRS, repeat=3):
    tails = [(3360, 68, a[0]), (3600, 69, a[1]),
             (11040, 68, b[0]), (11280, 69, b[1]),
             (26400, 68, c[0]), (26640, 69, c[1])]
    path = OUT / ("v_%d%d%d%d%d%d.mid" % (a[0], a[1], b[0], b[1], c[0], c[1]))
    patched, missing = pedal_take.patch(pedal_take.SRC, path, tails)
    if missing or len(patched) != 6:
        continue
    rep = hook_score.score_file(str(path))
    crit = {i["criterion"]: (i["points"], i["measured"]) for i in rep["criteria"]}
    results.append((rep["score"], rep["motif"]["bars"], rep["motif"]["coverage"],
                    a, b, c, path.name,
                    crit.get("contour"), crit.get("motif coverage"),
                    crit.get("variation on the third return"), crit.get("leaps per motif")))

results.sort(key=lambda r: -r[0])
print("candidates", len(results), "best first")
for r in results[:8]:
    print("%3d | motif %d bar cov %.2f | s1 %s s2 %s s4 %s | %s | contour %s | cov %s | var %s | leaps %s"
          % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]))
dist = {}
for r in results:
    dist[r[0]] = dist.get(r[0], 0) + 1
print("score distribution:", dict(sorted(dist.items())))
