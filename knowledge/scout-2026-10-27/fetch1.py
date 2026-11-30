"""Fetch public pages and GitHub search hits for the competitor scout. GET only, no auth."""
import json
import os
import urllib.request
import urllib.error

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ResearchScout/1.0"


def get(url, headers=None, timeout=45):
    h = {"User-Agent": UA, "Accept": "*/*"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers or {})
    except Exception as e:
        return None, str(e).encode(), {}


def main():
    targets = [
        ("cv_gallery_html", "https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery"),
        ("cv_gallery_md", "https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery.md"),
        ("cv_event", "https://cerebralvalley.ai/e/meta-ai-developer-hackathon"),
        ("cv_llms", "https://cerebralvalley.ai/llms.txt"),
    ]
    log = []
    for name, url in targets:
        code, body, hdrs = get(url)
        with open(os.path.join(OUT, name + ".bin"), "wb") as f:
            f.write(body)
        log.append((name, url, code, len(body), hdrs.get("content-type", "")))
    for row in log:
        print("%-16s %s  status=%s bytes=%s ct=%s" % row)

    # GitHub repository search, unauthenticated
    queries = [
        "meta-ai-developer-hackathon",
        "muse-spark hackathon",
        "meta global ai developer hackathon",
        "muse-spark-1.3",
    ]
    allrepos = {}
    for q in queries:
        url = "https://api.github.com/search/repositories?q=%s&sort=updated&order=desc&per_page=30" % urllib.parse.quote(q)
        code, body, _ = get(url)
        print("\n### query: %s -> status %s" % (q, code))
        if code != 200:
            print(body[:300])
            continue
        d = json.loads(body)
        print("total_count", d.get("total_count"))
        for r in d.get("items", []):
            allrepos[r["full_name"]] = r
            print("  %-45s created=%s pushed=%s stars=%s | %s" % (
                r["full_name"], r["created_at"][:10], r["pushed_at"][:10],
                r["stargazers_count"], (r.get("description") or "")[:110]))
    with open(os.path.join(OUT, "gh_repos.json"), "w", encoding="utf-8") as f:
        json.dump(allrepos, f, indent=1)
    print("\nunique repos:", len(allrepos))


if __name__ == "__main__":
    import urllib.parse
    main()
