#!/usr/bin/env python3
"""book.py: rebuild book records checker.

--check verifies the records the gate keeps in the project folder:
  REBUILD.md is present and not empty,
  audit.json is an object with unaudited_since and an audits list,
  signoff.json is a list of yes entries with date, words and files.
Prints "book ok ..." on success; prints "book check failed: ..." and exits 1
otherwise.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HEX64 = set("0123456789abcdef")


def repo_root():
    proc = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode == 0 and proc.stdout.strip():
        return Path(proc.stdout.strip()).resolve()
    return Path.cwd().resolve()


def is_hex64(value):
    return isinstance(value, str) and len(value) == 64 and all(c in HEX64 for c in value)


def check(root):
    problems = []

    rebuild = root / "REBUILD.md"
    if not rebuild.is_file():
        problems.append("REBUILD.md is missing")
    else:
        text = rebuild.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            problems.append("REBUILD.md is empty")

    audit_path = root / "audit.json"
    audit_count = 0
    if audit_path.is_file():
        try:
            audit = json.loads(audit_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            problems.append("audit.json is not valid JSON: " + str(exc))
            audit = None
        if audit is not None:
            if not isinstance(audit, dict):
                problems.append("audit.json is not an object")
            else:
                mark = audit.get("unaudited_since")
                if mark is not None and not isinstance(mark, str):
                    problems.append("audit.json: unaudited_since must be a string or null")
                audits = audit.get("audits", [])
                if not isinstance(audits, list):
                    problems.append("audit.json: audits must be a list")
                else:
                    audit_count = len(audits)
                    for i, entry in enumerate(audits):
                        if not isinstance(entry, dict):
                            problems.append("audit.json: audit " + str(i) + " is not an object")
    else:
        problems.append("audit.json is missing")

    signoff_path = root / "signoff.json"
    yes_count = 0
    if signoff_path.is_file():
        try:
            signoff = json.loads(signoff_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            problems.append("signoff.json is not valid JSON: " + str(exc))
            signoff = None
        if signoff is not None:
            if not isinstance(signoff, list):
                problems.append("signoff.json is not a list of yes entries")
            else:
                yes_count = len(signoff)
                for i, entry in enumerate(signoff):
                    where = "signoff.json: entry " + str(i)
                    if not isinstance(entry, dict):
                        problems.append(where + " is not an object")
                        continue
                    for key in ("date", "words", "files"):
                        if key not in entry:
                            problems.append(where + " is missing " + key)
                    if "date" in entry and not isinstance(entry["date"], str):
                        problems.append(where + ": date must be a string")
                    if "words" in entry and not isinstance(entry["words"], str):
                        problems.append(where + ": words must be a string")
                    files = entry.get("files")
                    if files is not None and not isinstance(files, dict):
                        problems.append(where + ": files must be an object")
                    elif isinstance(files, dict):
                        for path, value in files.items():
                            if value != "gone" and not is_hex64(value):
                                problems.append(
                                    where + ": " + str(path) + " must be a sha256 or gone"
                                )
    else:
        problems.append("signoff.json is missing")

    if problems:
        for problem in problems:
            print("book check failed: " + problem, file=sys.stderr)
        return 1
    print(
        "book ok: "
        + str(audit_count)
        + " audit(s), "
        + str(yes_count)
        + " yes entr(ies), REBUILD.md present"
    )
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="book.py", description="rebuild book records")
    parser.add_argument("--check", action="store_true", help="check the records")
    args = parser.parse_args(argv)
    if not args.check:
        parser.print_help()
        return 2
    return check(repo_root())


if __name__ == "__main__":
    sys.exit(main())
