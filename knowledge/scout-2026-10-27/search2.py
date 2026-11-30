"""Union several GitHub repository searches, then rank candidates by stars and recency."""
import json
import os
import time
import urllib.parse
import urllib.request
import urllib.error

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 ResearchScout/1.0"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


QUERIES = [
    ("meta-ai-developer-hackathon", "meta-ai-developer-hackathon"),
    ("meta global ai developer hackathon", "meta global ai developer hackathon"),
    ("muse-spark hackathon", "muse-spark hackathon"),
    ("hackathon muse-spark-open", "muse-spark-open hackathon"),
    ("hackathon sam-3.1", "sam-3.1 hackathon"),
    ("hackathon muse-image", "muse-image hackathon"),
    ("meta hackathon 2026", "meta hackathon 2026"),
    ("topic:meta-hackathon", "topic:meta-hackathon"),
]

repos = {}
for name, q in QUERIES:
    url = "https://api.github.com/search/repositories?q=%s&sort=stars&order=desc&per_page=30" % urllib.parse.quote(q)
    code, body = get(url)
    print("### %-40s status %s" % (name, code))
    if code != 200:
        print("   ", body[:200])
        time.sleep(3)
        continue
    d = json.loads(body)
    print("    total", d.get("total_count"))
    for r in d.get("items", []):
        key = r["full_name"]
        if key not in repos:
            repos[key] = {
                "full_name": key,
                "created_at": r["created_at"],
                "pushed_at": r["pushed_at"],
                "stars": r["stargazers_count"],
                "desc": r.get("description") or "",
                "topics": r.get("topics", []),
                "size_kb": r.get("size"),
                "license": (r.get("license") or {}).get("spdx_id"),
                "html_url": r["html_url"],
                "default_branch": r.get("default_branch"),
            }
    time.sleep(2.5)

print("\nunique repos:", len(repos))
ranked = sorted(repos.values(), key=lambda r: (-r["stars"], r["pushed_at"]), reverse=False)
ranked = sorted(repos.values(), key=lambda r: (-r["stars"],))
for r in ranked[:40]:
    print("%-52s stars=%-3s created=%s size=%sKB | %s" % (
        r["full_name"], r["stars"], r["created_at"][:10], r["size_kb"], r["desc"][:100]))

with open(os.path.join(OUT, "repos_union.json"), "w", encoding="utf-8") as f:
    json.dump(repos, f, indent=1)
