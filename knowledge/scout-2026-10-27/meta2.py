"""Per-repo metadata: commits, languages, and a hunt for any repo that overlaps our approach."""
import json
import os
import re
import subprocess
import urllib.request
import urllib.error

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 ResearchScout/1.0"
REPOS = [
    "masontmorris/unity-playtest-agent", "keylorpineda/ColonQuest", "Kylne700/torpor-muse",
    "FX-DOVE/opie-ai-movie-studio", "raahimnawaz/workbench-copilot", "StefanRohringer/muse-qc-cell",
    "Swayam13-exe/VoltProof", "Acookiefor2/script-or-ai", "vherediadepvops/ProofLab-AI",
    "LincForge/nerve-muse-sam", "bgaravelos/montivo", "Jaycee871/FrontierLab-Meta-Hackathon-2026",
    "oneiron-dev/muse-glimmer-afterglow", "1jsjs/sourcenote", "F0rger123/vault-hackathon-2026",
    "alsopgroup/lanemint-meta-hackathon", "dembenski/star-sprite",
]


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers or {})
    except Exception as e:
        return None, str(e).encode(), {}


def commits_count(full):
    code, body, hdrs = api("https://api.github.com/repos/%s/commits?per_page=1" % full)
    if code != 200:
        return code, None
    link = hdrs.get("Link", "")
    m = re.search(r"[?&]page=(\d+)>; rel=\"last\"", link)
    return code, (int(m.group(1)) if m else len(json.loads(body)))


out = {}
for full in REPOS:
    code, body, _ = api("https://api.github.com/repos/" + full)
    if code != 200:
        print("%-50s meta status %s" % (full, code))
        continue
    d = json.loads(body)
    ccode, ncommits = commits_count(full)
    out[full] = {
        "created_at": d["created_at"], "pushed_at": d["pushed_at"], "stars": d["stargazers_count"],
        "forks": d["forks_count"], "size_kb": d["size"], "lang": d.get("language"),
        "license": (d.get("license") or {}).get("spdx_id"), "desc": d.get("description"),
        "homepage": d.get("homepage"), "topics": d.get("topics", []), "commits": ncommits,
        "has_pages": d.get("has_pages"), "archived": d.get("archived"),
    }
    print("%-50s commits=%-5s size=%6sKB lang=%-12s stars=%s created=%s pushed=%s hp=%s" % (
        full, ncommits, d["size"], d.get("language"), d["stargazers_count"],
        d["created_at"][:16], d["pushed_at"][:16], (d.get("homepage") or "")[:40]))

with open(os.path.join(OUT, "repo_meta.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)

# overlap hunt over the saved description sweep
sweep = json.load(open(os.path.join(OUT, "repos_371.json"), encoding="utf-8"))
print("\n--- repos whose description mentions NES / retro / 8-bit:")
for k, v in sweep.items():
    if re.search(r"\bnes\b|retro|8[\s\-]?bit|8bit", v["desc"], re.I):
        print("  ", k, "|", v["desc"][:120])
print("\n--- repos whose description mentions game:")
for k, v in sweep.items():
    if re.search(r"\bgame\b|gaming|videogame", v["desc"], re.I):
        print("  ", k, "|", v["desc"][:130])
print("\n--- repos whose description mentions music or audio:")
for k, v in sweep.items():
    if re.search(r"\bmusic|\baudio|\bsong|sound", v["desc"], re.I):
        print("  ", k, "|", v["desc"][:130])
print("\n--- repos whose description mentions open weights / spark open / glimmer:")
for k, v in sweep.items():
    if re.search(r"spark[\s\-]?open|open[\s\-]?weight|glimmer", v["desc"], re.I):
        print("  ", k, "|", v["desc"][:130])
