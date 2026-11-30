import sys, time
sys.path.insert(0, r"D:/AI Agent Automations/Shared/projects/primordial-paradox/tools")
sys.path.insert(0, r"D:/AI Agent Automations/Shared/projects/primordial-paradox/tools/counterpoint")

import smt_counterpoint as smt

spec = smt.CounterpointSpec(tonic=0, mode="major", voices=("pulse 1", "triangle"), bars=4)
t0 = time.time()
r = smt.build_texture(spec, form="species", seed=1, timeout_ms=30000)
dt = time.time() - t0
print("result:", "UNSAT" if r is None else "SAT", "in %.1fs" % dt)
if r:
    for name, grid in r["grid"].items():
        print(" ", name, " ".join(smt.rules.pitch_name(p) for p in grid))
    print("clean:", smt.check_clean(r)["verdict"])
