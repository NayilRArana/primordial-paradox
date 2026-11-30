"""Fetch public READMEs for selected competitor repos and pull out the scout fields."""
import json
import os
import re
import sys
import urllib.request
import urllib.error

OUT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(OUT, "readmes")
os.makedirs(DOCS, exist_ok=True)
UA = "Mozilla/5.0 ResearchScout/1.0"

MODELS = ["muse-spark-1.3", "muse-spark-1.2", "muse-spark-1.1", "muse-spark", "muse wonder", "muse-wonder",
          "muse-image", "muse image", "sam-3.1", "sam 3.1", "sam3", "muse-voice", "muse voice",
          "voice transcribe", "muse code", "glimmer", "muse-spark-open", "spark open", "llama"]
VIDEO = re.compile(r"https?://(?:www\.)?(youtube\.com|youtu\.be|loom\.com|vimeo\.com|drive\.google\.com)/[^\s\)\]\"<>]*", re.I)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return None, str(e).encode()


def get_readme(full_name):
    for br in ["HEAD"]:
        for name in ["README.md", "readme.md", "README.MD", "Readme.md", "README.markdown", "README.rst", "README.txt"]:
            url = "https://raw.githubusercontent.com/%s/%s/%s" % (full_name, br, name)
            code, body = fetch(url)
            if code == 200 and body:
                return name, body.decode("utf-8", "replace")
    return None, None


def main(repos):
    for full in repos:
        name, txt = get_readme(full)
        if not txt:
            print("\n=== %s : NO README at raw HEAD ===" % full)
            continue
        safe = full.replace("/", "__")
        with open(os.path.join(DOCS, safe + ".md"), "w", encoding="utf-8") as f:
            f.write(txt)
        low = txt.lower()
        models = sorted({m for m in MODELS if m in low})
        vids = sorted(set(VIDEO.findall(txt)))
        vidlinks = sorted(set(m.group(0) for m in VIDEO.finditer(txt)))
        tests = len(re.findall(r"\btest", low))
        words = len(txt.split())
        print("\n=== %s (%s) %d words, README=%s" % (full, "https://github.com/" + full, words, name))
        print("models mentioned:", ", ".join(models))
        print("video links:", vidlinks[:4])
        print("word 'test' count:", tests)
        # first meaningful paragraph
        paras = [p.strip() for p in re.split(r"\n\s*\n", txt) if len(p.strip()) > 80]
        joined = " ".join(paras[1:3])[:700] if len(paras) > 1 else (paras[0][:700] if paras else "")
        print("--- excerpt:", re.sub(r"\s+", " ", joined))
        # any explicit duration claim
        for m in re.finditer(r"[^\n]{0,80}\b(\d+)\s*(?:s\b|sec\b|seconds|minutes?|min\b)[^\n]{0,60}", txt, re.I):
            s = m.group(0).strip()
            if len(s) < 160:
                print("   dur:", s)


if __name__ == "__main__":
    main(sys.argv[1:])
