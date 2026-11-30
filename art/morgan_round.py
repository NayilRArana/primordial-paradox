import sys; sys.path.insert(0, "D:/AI Agent Automations/Shared/projects/primordial-paradox/art")
from morgan_loop import *
rnd = int(sys.argv[1]); src = sys.argv[2]
variants = json.loads(sys.argv[3])
res = []
for k, v in enumerate(variants):
    r = render(W + src, **v); tag = "r%d_%d" % (rnd, k); r.save(W + tag + "_48.png")
    res.append((judge(tag, r, rnd, "%s %s" % (src, v))[0], tag))
print(sorted(res, reverse=True))
