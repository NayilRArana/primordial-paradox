"""Checks for section 11 of COMPETITION-SCOUT-2026-10-27.md (card t_dc3c6464).

Section 11 must name our differentiator against each of the five Discord-side top threats, one line
each, with the artefact that backs it. This script also re-runs the structural checks that
section 8 of the same file already records, so an append cannot quietly break them.

Run: python check_diff.py
Exit 0 when every line prints PASS.
"""
import hashlib
import re
import sys
import time

MD = r"D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\COMPETITION-SCOUT-2026-10-27.md"
HEAD = "## 11. One line of differentiation"
THREATS = ["SproutVision", "Quetzal", "paper-bro", "Ankita", "Operacija Dvina"]

txt = open(MD, encoding="utf-8").read()
fails = []


def report(name, passed, detail=""):
    print("%-52s %s %s" % (name, "PASS" if passed else "FAIL", detail))
    if not passed:
        fails.append(name)


print("file:", MD)
print("bytes:", len(txt.encode("utf-8")), "lines:", len(txt.splitlines()))
print("stamp:", time.strftime("%Y-%m-%d %H:%M:%S"))
print("sha256:", hashlib.sha256(txt.encode("utf-8")).hexdigest())
print("")

report("section 11 heading present", HEAD in txt)
sec = txt[txt.index(HEAD):] if HEAD in txt else ""

rows = [ln for ln in sec.splitlines() if re.match(r"^\| \d+ \|", ln)]
report("section 11 rows", len(rows) == 5, "found %d, want 5" % len(rows))

named = 0
bad_rows = []
for name in THREATS:
    hits = [ln for ln in rows if name in ln]
    if len(hits) == 1:
        named += 1
    cells = [c.strip() for c in hits[0].strip().strip("|").split("|")] if hits else []
    if not hits:
        bad_rows.append((name, "no row names it"))
    elif len(cells) != 4:
        bad_rows.append((name, "%d cells, want 4" % len(cells)))
    elif not cells[2] or not cells[3]:
        bad_rows.append((name, "differentiator or artefact cell empty"))
report("each threat named once in a row", named == 5, "%d of 5" % named)
report("each row has differentiator and artefact", not bad_rows, str(bad_rows[:3]) if bad_rows else "")

if not sec.strip():
    report("section 11 is not empty", False)
else:
    report("section 11 is not empty", True, "%d words" % len(sec.split()))

bad = {c: txt.count(c) for c in ["\u2013", "\u2014", "\u2015", "\u2212"]}
report("long dashes in the whole file", sum(bad.values()) == 0, str(bad))

# regression checks carried from section 8 of the brief
i = txt.index("## 3. The 15 entries analysed")
j = txt.find("\n## ", i + 5)
s3 = txt[i:j]
i7 = txt.index("## 7. The ten highest leverage changes")
j7 = txt.find("\n## ", i7 + 5)
s7 = txt[i7:j7]
entry_rows = [ln for ln in s3.splitlines() if re.match(r"^\| \d+ \|", ln)]
change_rows = [ln for ln in s7.splitlines() if re.match(r"^\| \d+ \|", ln)]
report("section 3 entry rows still at least 8", len(entry_rows) >= 8, str(len(entry_rows)))
report("section 7 ranked rows still 10", len(change_rows) == 10, str(len(change_rows)))

print("")
print("result:", "ALL PASS" if not fails else "FAILED: " + ", ".join(fails))
sys.exit(0 if not fails else 1)
