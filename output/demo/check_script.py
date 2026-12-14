"""check_script.py: word count, banned words, dashes and network refs for the 90 s demo.

    python output/demo/check_script.py
Exit 0 only when every check passes.
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BANNED = ["passionate", "leverage", "journey", "unlock", "seamless", "innovative", "cutting-edge",
          "cutting edge", "synergy", "delve", "game-changer", "game changer", "robust", "tapestry",
          "testament", "elevate", "clean room", "cleanroom", "tests check everything"]
PATTERNS = [(r"\bit(?:'s| is| was) not\b[^.]*\bit(?:'s| is| was)\b", "it is not X, it is Y"),
            (r"\bnot (?:just|only)\b", "not just X"),
            ("[\u2013\u2014]", "em or en dash")]
LO, HI = 195, 235  # about 200 to 230 spoken words for 90 s


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


def main():
    fails = []
    s = read("script_slides.html")
    said = [html.unescape(m) for m in re.findall(r'data-say="1">(.*?)</div>', s, re.S)]
    words = sum(len(t.split()) for t in said)
    print("slides with speech:", len(said), "| spoken words:", words, "| per slide:", [len(t.split()) for t in said])
    if not LO <= words <= HI:
        fails.append("word count %d outside %d to %d" % (words, LO, HI))
    spoken = " ".join(said).lower()
    for w in BANNED:
        if re.search(r"\b" + re.escape(w) + r"\b", spoken):
            fails.append("banned word in speech: " + w)
    for pat, name in PATTERNS:
        if re.search(pat, spoken):
            fails.append("pattern in speech: " + name)
    for name in ("script_slides.html", "diagram.html", "FACTS.md", "build_demo.py", "check_script.py"):
        p = os.path.join(HERE, name)
        if os.path.exists(p) and re.search("[\u2013\u2014]", read(name)):
            fails.append("dash in " + name)
    for name in ("script_slides.html", "diagram.html"):
        if re.search(r"\b(?:\d+|one|two|three|four|five|six|seven|eight)\s+(?:sound\s+)?channels?\b", read(name), re.I):
            fails.append("channel count in " + name)
    for name in ("script_slides.html", "diagram.html"):
        txt = read(name)
        if re.search(r"(?:src|href)=[\"']https?:|url\(\s*[\"']?https?:|@import|<link ", txt):
            fails.append("network reference in " + name)
    print("FAIL: " + "; ".join(fails) if fails else "PASS: word count, banned words, dashes, channel count, network")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
