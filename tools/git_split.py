#!/usr/bin/env python3
"""Build two LOCAL git repos from the primordial-paradox working tree (never pushes, no remotes).

  primordial-paradox        baseline commit + one commit per hackathon lane
  primordial-paradox-ember  same history (cloned), plus a README commit for the Meta Muse Ember hackathon

Baseline = the tree as it was before the Ember hackathon (started 2026-11-28):
  * a file with a <name>.bak-<date>-<tag> backup dated >= CUTOFF uses the EARLIEST such backup;
  * a directory with such a backup (data/receipts.bak-20261128-bake) is treated the same way;
  * a file created (birth time) on or after the cutoff with no backup is absent from the baseline;
  * a file only modified after the cutoff with no backup cannot be rebuilt: current version used
    (counted and printed as UNCERTAIN).
Hackathon commits = the current tree vs that baseline, split by lane (LANES below).

Usage:  python tools/git_split.py --plan       (counts only, writes nothing)
        python tools/git_split.py --build      (re-runnable: removes and rebuilds both repos)
Re-run safe: the main repo's .git lives in the project folder; the ember repo is a sibling folder.
No em or en dashes, no credential reads: files named like credentials are excluded by name and never opened.
"""
import datetime
import fnmatch
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMBER = ROOT.parent / "primordial-paradox-ember"
CUTOFF_STR = "20261128"
CUTOFF_TS = datetime.datetime(2026, 11, 28).timestamp()
IDENT = ["-c", "user.name=primordial-paradox dev", "-c", "user.email=dev@example.invalid",
         "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", "-c", "core.safecrlf=false"]
MAX_BYTES = 5 * 1024 * 1024
AI_CACHE_MAX = 250 * 1024
BAK_RE = re.compile(r"^(?P<base>.+)\.bak-(?P<date>\d{8})(?:-(?P<tag>.*))?$")
BLOCK_BEGIN = "# BEGIN git_split managed block"
BLOCK_END = "# END git_split managed block"
IGNORE_BLOCK = """\
# Backups and logs
*.bak*
*.log
*.err
# Python and tool caches
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
.tmp-test/
.hermes-tmp.*/
node_modules/
# Generated trees and binaries (tool outputs, art scratch dirs, rendered audio; ogg and mid stay)
tools/output/
art/_portrait_meta/
art/_v6_out/
art/_v8/
art/_rum_out/
assets/**/*.wav
assets/**/*.mp3
output/*.mp4.part
out/
*.exe
*.dll
*.win
*.zip
*.7z
*.apk
*.obj
*.pdb
*.so
# Credential-like names (never committed, never read)
.env
.env.*
*token*
*secret*
*credential*
auth.json
*.pem
*.key
# Large audio and streams are also dropped by size (over 5 MB) in git_split.py
"""
# lane name -> list of path regexes (first lane that matches wins, in this order)
LANES = [
    ("ai-cache", [r"^data/ai_cache/"]),
    ("credits", [r"(^|/)credits\.json$", r"^CREDITS\.md$", r"knowledge/NODE-ROUTING", r"knowledge/polish_ember_log_"]),
    ("tests-tools", [r"^tests/", r"^tools/"]),
    ("police", [r"police"]),
    ("saves", [r"save", r"corrupt"]),
    ("calm-world-pedestrians", [r"calm", r"pedestrian", r"carpark", r"encounter", r"maps/", r"palette"]),
    ("morality-equipment-gun", [r"moral", r"gun", r"kirin", r"equip", r"items", r"shop", r"ring", r"mercy", r"status", r"powers"]),
    ("patterns", [r"pattern", r"bullet", r"dodge", r"godly"]),
    ("dialogue", [r"dialogue", r"talk", r"intro", r"scenes", r"story", r"england", r"cutscene"]),
]


def git(*args, cwd=ROOT, inp=None, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, input=inp, capture_output=True, check=False)
    if check and r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), r.stderr.decode("utf8", "replace")))
    return r.stdout


def rel(p):
    return p.relative_to(ROOT).as_posix()


def write_ignore():
    gi = ROOT / ".gitignore"
    text = gi.read_text(encoding="utf8") if gi.exists() else ""
    if BLOCK_BEGIN in text:
        text = text[: text.index(BLOCK_BEGIN)].rstrip("\n") + "\n"
    text += "\n" + BLOCK_BEGIN + "\n" + IGNORE_BLOCK + BLOCK_END + "\n"
    gi.write_text(text, encoding="utf8", newline="\n")


def candidates():
    """Current-tree files git would track (honours .gitignore) minus the size rules."""
    out = git("ls-files", "-co", "--exclude-standard", "-z").split(b"\0")
    kept, dropped = [], []
    for b in out:
        if not b:
            continue
        p = b.decode("utf8", "surrogateescape")
        fp = ROOT / p
        if not fp.is_file():
            continue
        sz = fp.stat().st_size
        if sz > MAX_BYTES or (p.startswith("data/ai_cache/") and sz > AI_CACHE_MAX):
            dropped.append((p, sz))
        else:
            kept.append(p)
    return kept, dropped


def find_backups():
    """Map relative path of file or dir -> earliest backup path (date >= CUTOFF), via a pruned walk."""
    best = {}
    skip = {".git", ".venv", "output", "build", "out", "__pycache__", "node_modules", ".pytest_cache", ".ruff_cache"}
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in skip and not (Path(dp, d).relative_to(ROOT).as_posix() == "knowledge/study")]
        for n in list(fns) + list(dns):
            m = BAK_RE.match(n)
            if not m or m["date"] < CUTOFF_STR:
                continue
            bp = Path(dp, n)
            key = rel(Path(dp, m["base"]))
            st = bp.stat().st_mtime
            cur = best.get(key)
            if cur is None or (m["date"], st) < (cur[0], cur[1]):
                best[key] = (m["date"], st, bp)
    return {k: v[2] for k, v in best.items()}


def plan():
    kept, dropped = candidates()
    baks = find_backups()
    kept_set = set(kept)
    base = {}      # path -> source file Path for baseline
    hack = set()   # paths changed or added in the hackathon
    uncertain = []
    deleted = []
    for p in kept:
        fp = ROOT / p
        if p in baks and baks[p].is_file():
            base[p] = baks[p]
            hack.add(p)
            continue
        # inside a backed-up directory?
        parts = p.split("/")
        handled = False
        for i in range(1, len(parts)):
            d = "/".join(parts[:i])
            if d in baks and baks[d].is_dir():
                sub = "/".join(parts[i:])
                cand = baks[d] / sub
                if cand.is_file():
                    base[p] = cand
                hack.add(p)  # changed or added
                handled = True
                break
        if handled:
            continue
        st = fp.stat()
        birth = getattr(st, "st_birthtime", st.st_ctime)
        if birth >= CUTOFF_TS:
            hack.add(p)      # new in hackathon, absent from baseline
        else:
            base[p] = fp
            if st.st_mtime >= CUTOFF_TS:
                uncertain.append(p)
    # files that only existed in a backup dir (deleted in the hackathon)
    for d, bd in baks.items():
        if bd.is_dir():
            for dp, _, fns in os.walk(bd):
                for n in fns:
                    sub = Path(dp, n).relative_to(bd).as_posix()
                    p = d + "/" + sub
                    if p not in kept_set and (bd / sub).stat().st_size <= MAX_BYTES:
                        base[p] = bd / sub
                        hack.add(p)
                        deleted.append(p)
    return kept, dropped, baks, base, hack, uncertain, deleted


def lane_of(p):
    pl = p.lower()
    for name, pats in LANES:
        if any(re.search(x, pl) for x in pats):
            return name
    return "other"


def build():
    kept, dropped, baks, base, hack, uncertain, deleted = plan()
    for d in (ROOT / ".git", EMBER):
        if d.exists():
            shutil.rmtree(d, onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    git("init", "-q", "-b", "main")
    git("config", "core.autocrlf", "false")
    ex = ROOT / ".git" / "info" / "exclude"
    ex.parent.mkdir(exist_ok=True)
    ex.write_text("# files over the size limits (git_split.py)\n" + "\n".join("/" + p for p, _ in dropped) + "\n", encoding="utf8", newline="\n")
    # baseline: index built from backup or current content
    paths = sorted(base)
    shas = git("hash-object", "-w", "--stdin-paths", inp=("\n".join(str(base[p]) for p in paths) + "\n").encode("utf8")).decode().split()
    assert len(shas) == len(paths), (len(shas), len(paths))
    info = "".join("100644 %s\t%s\0" % (s, p) for s, p in zip(shas, paths)).encode("utf8", "surrogateescape")
    git("update-index", "--add", "-z", "--index-info", inp=info)
    git(*IDENT, "commit", "-q", "-m", "baseline before Ember hackathon (state before 2026-11-28)")
    # lane commits: hackathon files at current content (or removed if deleted)
    lanes = {}
    for p in sorted(hack):
        lanes.setdefault(lane_of(p), []).append(p)
    order = [n for n, _ in LANES] + ["other"]
    for name in order:
        ps = lanes.get(name)
        if not ps:
            continue
        add = [p for p in ps if (ROOT / p).is_file() and p in set(kept)]
        rm = [p for p in ps if p not in set(kept)]
        if add:
            git("add", "--pathspec-from-file=-", "--pathspec-file-nul", "-f", inp=("\0".join(add) + "\0").encode("utf8", "surrogateescape"))
        for p in rm:
            git("rm", "-q", "--cached", "--ignore-unmatch", "--", p)
        git(*IDENT, "commit", "-q", "--allow-empty", "-m", "Ember hackathon changes 2026-11-28 onward: " + name)
    # .gitignore itself and anything else still untracked/modified goes in a final housekeeping commit
    git("add", ".gitignore")
    git(*IDENT, "commit", "-q", "--allow-empty", "-m", "Ember hackathon changes 2026-11-28 onward: gitignore and housekeeping")
    # ember repo: clone, then README commit
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(ROOT), str(EMBER)], check=True, capture_output=True)
    (EMBER / "README-PROJECT.md").write_bytes((ROOT / "README.md").read_bytes()) if (ROOT / "README.md").exists() else None
    (EMBER / "README.md").write_text(ember_readme(), encoding="utf8", newline="\n")
    git("add", "README.md", "README-PROJECT.md", cwd=EMBER)
    git(*IDENT, "commit", "-q", "-m", "README for the Meta Muse Ember hackathon", cwd=EMBER)
    git("remote", "remove", "origin", cwd=EMBER, check=False)
    print("lanes:", {k: len(v) for k, v in lanes.items()})
    print("baseline files:", len(base), "hackathon paths:", len(hack), "uncertain:", len(uncertain),
          "dropped(size):", len(dropped), "deleted-in-hackathon:", len(deleted))


def ember_readme():
    return """# primordial-paradox (Meta Muse Ember hackathon repo)

Local-only history of a GameMaker (Igor/YYC) 8-bit style RPG with a bullet-hell dodge, talk-for-mercy battles and
an NES-flavoured pipeline. This repository exists to show exactly what was done for the Meta Muse Ember hackathon.

## Hackathon
- Started 2026-11-28; work in this history runs from then onward (the baseline commit is the tree before it).
- Review with: `git diff <baseline>..HEAD` (the first commit is the baseline; the rest are one commit per lane:
  credits, tests-tools, police, saves, calm world and pedestrians, morality/equipment/gun, patterns, dialogue).
- Plan: knowledge/POLISH-PLAN-2026-11-28.md. Ember use logs: knowledge/polish_ember_log_*.md. Node routing:
  knowledge/NODE-ROUTING-2026-11-30.md. Credits and spend: data/credits.json.

## Nodes used
- Muse Ember (design, copy, vision critique; tools/meta_client.py)
- Muse Image (art generation and critique)
- Gemini (independent review per lane; tools/ai_client.py with PP_AI_BACKEND=gemini)
- Kaggle (offloaded compute and jobs)
- Pine (Linux shard for the test suite; tools/pine_offload.py)
- Claude as coordinator (plans, critiques, checks; does not do the volume work)

## Running the tests
    python -m pytest tests -q
Some tests are marked windows_only, host_png_bytes, needs_git_checkout or monorepo (see pytest.ini) and skip with a reason
when the host or checkout cannot run them. Generated trees (output/, build/, caches) and files over 5 MB are not in git.

The original project README is kept as README-PROJECT.md.
"""


if __name__ == "__main__":
    write_ignore()
    if "--build" in sys.argv:
        build()
    else:
        if not (ROOT / ".git").exists():
            git("init", "-q", "-b", "main")
        kept, dropped, baks, base, hack, uncertain, deleted = plan()
        lanes = {}
        for p in hack:
            lanes.setdefault(lane_of(p), []).append(p)
        print("tracked candidates:", len(kept), "dropped by size:", len(dropped))
        print("backed-up keys:", len(baks), "baseline:", len(base), "hackathon paths:", len(hack),
              "uncertain:", len(uncertain), "deleted:", len(deleted))
        print({k: len(v) for k, v in lanes.items()})
        for p, s in sorted(dropped, key=lambda x: -x[1])[:5]:
            print("dropped", p, s)
