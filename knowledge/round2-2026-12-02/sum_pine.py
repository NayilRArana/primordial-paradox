import json, sys, glob

total_pass = total_fail = 0
for path in sorted(glob.glob(sys.argv[1])):
    d = json.load(open(path))
    print(path, list(d.keys()))
    # print any summary-ish fields
    for k, v in d.items():
        if k in ("files",):
            continue
        s = str(v)
        print(" ", k, s[:200])
    print()
