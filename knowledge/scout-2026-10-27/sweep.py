"""Sweep every public repo that self-tags this event, then count model mentions in descriptions."""
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.error

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 ResearchScout/1.0"


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


rows = {}
q = urllib.parse.quote("meta-ai-developer-hackathon")
for page in range(1, 5):
    url = ("https://api.github.com/search/repositories?q=%s&sort=updated&order=desc&per_page=100&page=%d" % (q, page))
    code, body = api(url)
    print("page", page, "status", code)
    if code != 200:
        print(body[:300])
        time.sleep(5)
        continue
    d = json.loads(body)
    items = d.get("items", [])
    print("  items", len(items), "total_count", d.get("total_count"))
    for r in items:
        rows[r["full_name"]] = {
            "created_at": r["created_at"], "pushed_at": r["pushed_at"], "stars": r["stargazers_count"],
            "desc": (r.get("description") or ""), "topics": r.get("topics", []), "size_kb": r.get("size"),
            "license": (r.get("license") or {}).get("spdx_id"), "url": r["html_url"], "lang": r.get("language"),
        }
    if len(items) < 100:
        break
    time.sleep(7)

print("\nrepos captured:", len(rows))
with open(os.path.join(OUT, "repos_371.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=1)

# counts over descriptions
terms = {
    "sam 3.1 / sam-3.1 / SAM3": r"sam[\s\-]?3(\.1)?\b|sam3",
    "muse spark": r"muse[\s\-]?spark",
    "muse spark open (open weights)": r"muse[\s\-]?spark[\s\-]?open|spark open",
    "muse image": r"muse[\s\-]?image",
    "muse wonder": r"muse[\s\-]?wonder",
    "muse code": r"muse[\s\-]?code",
    "voice transcribe / muse voice": r"voice[\s\-]?transcribe|muse[\s\-]?voice",
    "glimmer": r"glimmer",
    "llama": r"\bllama",
    "agent / multi-agent": r"\bagent",
    "game": r"\bgame\b|gaming|videogame",
    "nes / retro / 8-bit": r"\bnes\b|retro|8[\s\-]?bit|8bit",
    "music / audio": r"\bmusic|audio|\bsong|sound",
    "video": r"\bvideo",
    "benchmark / eval": r"benchmark|eval",
    "robot / hardware": r"\brobot|hardware|arm\b|drone|sensor",
    "finance / fintech": r"financ|invoice|payment|vat|account|tax",
    "health / medical": r"health|medical|clinical|patient|nurse|doctor",
    "education / students": r"educat|student|school|teach",
}
print("\nterm counts across %d public repo descriptions:" % len(rows))
counts = {}
for label, pat in terms.items():
    n = sum(1 for r in rows.values() if re.search(pat, r["desc"], re.I))
    counts[label] = n
    print("  %-34s %d" % (label, n))

created = [r["created_at"][:10] for r in rows.values()]
from collections import Counter
print("\ncreated_at distribution:", dict(sorted(Counter(created).items())))
print("with any license:", sum(1 for r in rows.values() if r["license"]))
print("stars>0:", sum(1 for r in rows.values() if r["stars"] > 0))

# same-event repos whose description names a model, sorted by size (substance proxy)
cand = [(k, v) for k, v in rows.items() if re.search(r"muse|sam[\s\-]?3", v["desc"], re.I)]
cand.sort(key=lambda kv: -(kv[1]["size_kb"] or 0))
print("\ntop 25 by repo size (KB), model named in description:")
for k, v in cand[:25]:
    print("  %-50s %6sKB %s | %s" % (k, v["size_kb"], v["created_at"][:10], v["desc"][:80]))
