"""Print the failing lines of a gate log as one GitHub error annotation, so the failure can be read through the
public check-runs annotations API without log access. Usage: python tools/ci_annotate.py gate.log"""
import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
keep = [ln for ln in text.splitlines()
        if re.match(r"(FAILED|ERROR|FAIL |E  |== |.*Error)", ln) or " passed" in ln or " failed" in ln]
msg = "\n".join(keep)[-30000:] or text[-30000:]
msg = msg.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
print("::error title=gate-log::" + msg)
