"""Checks for COMPETITION-SCOUT-2026-10-27.md: dashes, URL coverage, row counts, and the two live facts."""
import json
import os
import re
import time
import urllib.request
import urllib.error

MD = r"D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\COMPETITION-SCOUT-2026-10-27.md"
OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 ResearchScout/1.0"

txt = open(MD, encoding="utf-8").read()
lines = txt.splitlines()
print("file:", MD)
print("bytes:", len(txt.encode("utf-8")), "lines:", len(lines), "words:", len(txt.split()))
print("stamp:", time.strftime("%Y-%m-%d %H:%M:%S %Z"))

bad = {c: txt.count(c) for c in ["\u2013", "\u2014", "\u2015", "\u2212"]}
print("long dash count:", bad, "->", "PASS" if sum(bad.values()) == 0 else "FAIL")

urls = set(re.findall(r"https?://[^\s\)\]\"<>,|]+", txt))
print("distinct URLs:", len(urls))

# table rows in section 3 (entry rows) and section 7 (ranked changes)
def section(name):
    i = txt.index(name)
    j = txt.find("\n## ", i + 5)
    return txt[i: j if j != -1 else len(txt)]

s3 = section("## 3. The 15 entries analysed")
s37 = section("### 3.2 The reference class")
s7 = section("## 7. The ten highest leverage changes")

def rows(block, needle):
    return [ln for ln in block.splitlines() if ln.startswith("|") and needle in ln]

entry_rows = [ln for ln in s3.splitlines() if re.match(r"^\| \d+ \|", ln)]
winner_rows = [ln for ln in s37.splitlines() if "http" in ln]
change_rows = [ln for ln in s7.splitlines() if re.match(r"^\| \d+ \|", ln)]
print("section 3 entry rows:", len(entry_rows), "->", "PASS" if len(entry_rows) >= 8 else "FAIL")
print("section 3.2 winner rows:", len(winner_rows))
print("section 7 ranked rows:", len(change_rows), "->", "PASS" if len(change_rows) == 10 else "FAIL")

# each ranked change carries an owner lane and a check: a row must have 8 cells with non empty 7th and 8th
bad_rows = []
for ln in change_rows:
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if len(cells) < 7 or not cells[5] or not cells[6]:
        bad_rows.append((len(cells), ln[:60]))
print("ranked rows missing lane or check:", len(bad_rows), "->", "PASS" if not bad_rows else bad_rows)

# entries with a github URL per row
no_url = [ln[:50] for ln in entry_rows if "github.com" not in ln]
print("entry rows without a github URL:", len(no_url), "->", "PASS" if not no_url else no_url)

# live re-check of the two headline facts
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

code, body = get("https://api.github.com/search/repositories?q=meta-ai-developer-hackathon&per_page=1")
print("github total_count now:", json.loads(body).get("total_count") if code == 200 else code)

code, body = get("https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery.md")
print("gallery.md status now:", code)
code, body = get("https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery")
raw = body.decode("utf-8", "replace")
esc = raw.replace('\\"', '"')
m = re.search(r'"showHackathonGallery":(true|false)', esc)
print("gallery html status:", code, "bytes:", len(raw), "showHackathonGallery:", m.group(1) if m else "NOT FOUND")
m2 = re.search(r'"hackathonPublicVotingEnabled":(true|false)', esc)
print("hackathonPublicVotingEnabled:", m2.group(1) if m2 else "NOT FOUND")
m3 = re.search(r'"hackathonGalleryWhitelistedSubmissionIds":(null|\[[^\]]*\])', esc)
print("whitelistedSubmissionIds:", (m3.group(1) if m3 else "NOT FOUND")[:40])

# quote fidelity: the closing comment cites one quoted line from a public page; check it is in this file
QUOTE = "One link; every model call has a timeout and a fallback"
print("quote check ->", "PASS" if QUOTE in txt else "FAIL", "|", QUOTE)
