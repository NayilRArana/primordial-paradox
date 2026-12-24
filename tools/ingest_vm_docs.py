"""Refresh the engine notes in bullet-hell-engine/engines from a Taiga OCR extract.

Usage (from projects/primordial-paradox):
    python tools/ingest_vm_docs.py [--extract PATH] [--check]

Default extract: projects/arananet/alignerr/taiga-docs-extract-2026-12-23.md
Writes: bullet-hell-engine/engines/ENGINE-NOTES.generated.md and prints a summary.
--check only reports what would change and exits 1 when the generated file is stale.

The real VM files (engines/, RUNBOOK.md, REBUILD.md, MILESTONE-4-DETAILS.md), when
present beside this script's output folder, are listed in the notes with sizes so the
merge can be confirmed at a glance.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PP = HERE.parent
ENGINES = PP / "bullet-hell-engine" / "engines"
DEFAULT_EXTRACT = PP.parent / "arananet" / "alignerr" / "taiga-docs-extract-2026-12-23.md"
OUT = ENGINES / "ENGINE-NOTES.generated.md"

KEYS = ("engines.", "--tier", "RUNBOOK", "REBUILD.md", "MILESTONE-4-DETAILS", "PP-engine-backup",
        "RUNBOOK.md", "hears no words", "twice the notes", "no network", "pillow", "venv")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(extract: Path) -> list[str]:
    seen = set()
    hits = []
    for block in re.split(r"\n## ", extract.read_text(encoding="utf-8", errors="replace")):
        if not block.strip():
            continue
        t = block.split("\n", 1)[0].strip()
        body = block.split("\n", 1)[1].strip() if "\n" in block else ""
        low = body.lower()
        if any(k.lower() in low for k in KEYS):
            key = hashlib.sha1(body.encode("utf-8", "replace")).hexdigest()[:10]
            if key in seen:
                continue
            seen.add(key)
            hits.append("### %s\n\n%s\n" % (t, body))
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract", default=str(DEFAULT_EXTRACT))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    extract = Path(a.extract)
    if not extract.is_file():
        print("no extract at", extract)
        return 2
    hits = collect(extract)
    real = []
    for name in ("RUNBOOK.md", "REBUILD.md", "MILESTONE-4-DETAILS.md"):
        p = ENGINES / name
        real.append("- %s: %s" % (name, ("%d bytes, sha256 %s" % (p.stat().st_size, sha(p)[:12])) if p.is_file()
                                  else "not landed yet"))
    text = ("# Engine notes from the Taiga read (generated, do not hand edit)\n\n"
            "Extract: %s (%d bytes, sha256 %s)\n\nMatching blocks: %d\n\n"
            "## Real VM files present\n\n%s\n\n## Matched blocks\n\n%s"
            % (extract.name, extract.stat().st_size, sha(extract)[:12], len(hits), "\n".join(real), "\n".join(hits)))
    if a.check:
        cur = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if cur == text:
            print("notes current: %d blocks, %d bytes" % (len(hits), len(text)))
            return 0
        print("notes stale: would write %d bytes (%d blocks)" % (len(text), len(hits)))
        return 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s: %d blocks, %d bytes; real files present: %d of 3" % (
        OUT.name, len(hits), len(text), sum(1 for r in real if "bytes" in r)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
