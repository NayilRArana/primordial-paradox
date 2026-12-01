#!/usr/bin/env python3
"""qa_gate.py: the one local and CI entry point for the quality gates (QA audit 2026-12-01).

Stages, in order. A stage that fails stops the run unless --keep-going is given.

  audit      dash scan (no em or en dash in tracked text), JSON validity, tools/check_data.py,
             tools/check_project.py. Seconds. Needs no GameMaker, no Windows, no network.
  tests      pytest tests/ with the baseline in tests/known_failures.json applied by tests/conftest.py:
             a listed test is an xfail with its category, an unlisted failure is a new regression and
             fails the gate. Unit and integration tests are one pytest run today (see docs/QA.md). That run
             includes tests/test_runtime_reference_models.py (2026-12-01): Python reference models of the calm
             unlock (pp_calm_first_missing and friends) and the save flag allow list, executed against the real
             data/encounters/all.json and data/flags.json with synthetic ledgers.
  checklist  tools/check_release_checklist.py on the release checklist file. Advisory unless --strict.
  playtest   (only with --playtest, Windows only) tools/play_demo.py scripted run. Never in CI.
  manual     prints the manual playtest list from docs/QA.md. A person signs it; the tool cannot.

Usage:
  python tools/qa_gate.py                  # audit + tests + checklist
  python tools/qa_gate.py --stage audit    # one stage (repeatable)
  python tools/qa_gate.py --ci             # what .github/workflows/ci.yml runs (no playtest, no manual)
  python tools/qa_gate.py --offload        # tests on Pine through arananet/pine/pine_offload.py (monorepo only)
  python tools/qa_gate.py --strict         # advisory failures also fail the gate
Exit code 0 only when every selected stage passes.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT_EXT = (".gml", ".json", ".md", ".py", ".ps1", ".vbs", ".yy", ".yyp", ".txt", ".yml", ".yaml")
SKIP_DIRS = {".git", "study", "build", "__pycache__", ".pytest_cache", ".venv", "node_modules"}
EM, EN = "\u2014", "\u2013"
CHECKLIST = os.path.join("knowledge", "RELEASE-CHECKLIST-2026-11-02.md")


def tracked_files():
    """Tracked files when git answers, else a walk. Backups (.bak-) are never part of the gate."""
    try:
        out = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, stdin=subprocess.DEVNULL,
                             timeout=60)
        if out.returncode == 0 and out.stdout:
            names = [n for n in out.stdout.decode("utf-8", "replace").split("\0") if n]
            return [n for n in names if ".bak-" not in n]
    except (OSError, subprocess.SubprocessError):
        pass
    names = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            if ".bak-" not in f:
                names.append(os.path.relpath(os.path.join(dirpath, f), ROOT))
    return names


def dash_scan(files):
    bad = []
    for rel in files:
        if not rel.lower().endswith(TEXT_EXT) or rel.split("/")[0] == "knowledge" and "/study/" in rel:
            continue
        try:
            with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as fh:
                for n, line in enumerate(fh, 1):
                    if EM in line or EN in line:
                        bad.append("%s:%d" % (rel, n))
        except (OSError, UnicodeDecodeError):
            continue
    return bad


def json_validity(files):
    bad = []
    for rel in files:
        if not rel.lower().endswith(".json"):
            continue
        try:
            with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as fh:
                json.load(fh)
        except (ValueError, UnicodeDecodeError) as exc:
            bad.append("%s: %s" % (rel, str(exc)[:100]))
        except OSError:
            continue
    return bad


def baseline_ratchet():
    """The known failure list may only shrink: more rows than max_rows is a new failure being blessed."""
    path = os.path.join(ROOT, "tests", "known_failures.json")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        print("  baseline ratchet: cannot read tests/known_failures.json: %s" % exc)
        return False
    rows, cap = len(data.get("tests", {})), data.get("max_rows", 0)
    print("  baseline ratchet: %d known failing test(s), ceiling %d" % (rows, cap))
    return rows <= cap


def run(cmd, label):
    print("  $ " + " ".join(cmd), flush=True)
    t = time.time()
    code = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL).returncode
    print("  %s: exit %d in %.0fs" % (label, code, time.time() - t), flush=True)
    return code == 0


def ensure_mirror():
    """game/datafiles is generated and gitignored, so a clean checkout (CI) lacks it. Build it the way run.ps1 does."""
    if os.path.isdir(os.path.join(ROOT, "game", "datafiles")):
        return True
    print("  game/datafiles absent (clean checkout): building the mirror with sync_data.py and sync_art.py")
    ok = run([sys.executable, os.path.join("tools", "sync_data.py")], "sync_data")
    ok &= run([sys.executable, os.path.join("tools", "sync_art.py")], "sync_art")
    return ok


def stage_audit(a):
    if not ensure_mirror():
        return False
    files = tracked_files()
    ok = True
    bad = dash_scan(files)
    print("  dash scan: %d file(s) scanned, %d hit(s)" % (len(files), len(bad)))
    for b in bad[:20]:
        print("    DASH " + b)
    ok &= not bad
    bad = json_validity(files)
    print("  json validity: %d invalid" % len(bad))
    for b in bad[:20]:
        print("    JSON " + b)
    ok &= not bad
    ok &= baseline_ratchet()
    ok &= run([sys.executable, os.path.join("tools", "check_data.py")], "check_data")
    ok &= run([sys.executable, os.path.join("tools", "check_project.py")], "check_project")
    ok &= run([sys.executable, os.path.join("tools", "audit_xref.py")], "audit_xref (every referenced id exists)")
    ok &= run([sys.executable, os.path.join("tools", "audit_gml_calls.py")], "audit_gml_calls (defined pp_ functions, legal argument counts)")
    ok &= run([sys.executable, os.path.join("tools", "check_text_fit.py")], "check_text_fit")
    # Advisory today (4 inputs are known to be missing from the commit, see the audit); --strict makes it a gate.
    inputs = run([sys.executable, os.path.join("tools", "check_test_inputs.py")], "check_test_inputs (advisory)")
    ok &= inputs or not a.strict
    return ok


def stage_tests(a):
    if a.offload:
        pine = os.path.normpath(os.path.join(ROOT, "..", "arananet", "pine", "pine_offload.py"))
        bg = os.path.normpath(os.path.join(ROOT, "..", "arananet", "manager", "guard", "bg_run.py"))
        if not (os.path.exists(pine) and os.path.exists(bg)):
            print("  --offload needs the monorepo (pine_offload.py and guard/bg_run.py are absent here)")
            return False
        log = os.path.join(ROOT, "output", "qa_offload.log")
        return run([sys.executable, bg, "--name", "qa-offload", "--startup", "60", "--stall", "900", "--max", "3600",
                    "--log", log, "--", sys.executable, pine, "--name", "qa"], "pine offload (results in "
                    "arananet/pine/data/results/offload-qa-*.json)")
    cmd = [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider", "-rfEX", "--tb=short"]
    if a.ci:
        os.environ["PP_CLEAN_CHECKOUT"] = "1"
        cmd += ["--maxfail=200"]
    if a.pytest_args:
        cmd += a.pytest_args.split()
    return run(cmd, "pytest")


def stage_checklist(a):
    path = os.path.join(ROOT, CHECKLIST)
    if not os.path.exists(path):
        print("  release checklist file absent, skipped")
        return True
    ok = run([sys.executable, os.path.join("tools", "check_release_checklist.py"), CHECKLIST], "release checklist")
    return ok or not a.strict


def stage_playtest(a):
    if sys.platform != "win32":
        print("  playtest needs Windows and the built game; not run here")
        return not a.strict
    return run([sys.executable, os.path.join("tools", "play_demo.py"), "--help"], "play_demo (smoke only; the real "
               "take is a human started run, see docs/QA.md)")


def stage_manual(a):
    print("  manual: a person plays the build and signs docs/QA.md section 'Manual playtest'.")
    print("  The gate cannot pass this for you. Record the result in knowledge/PLAYTEST-<date>.md.")
    return True


STAGES = {"audit": stage_audit, "tests": stage_tests, "checklist": stage_checklist,
          "playtest": stage_playtest, "manual": stage_manual}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", action="append", choices=sorted(STAGES))
    ap.add_argument("--ci", action="store_true", help="the CI set: audit and tests only")
    ap.add_argument("--offload", action="store_true", help="run the tests stage on Pine (monorepo only)")
    ap.add_argument("--playtest", action="store_true", help="also run the playtest stage (Windows only)")
    ap.add_argument("--strict", action="store_true", help="advisory stages also fail the gate")
    ap.add_argument("--keep-going", action="store_true", help="run later stages after a failure")
    ap.add_argument("--pytest-args", default="", help="extra pytest arguments, one string")
    a = ap.parse_args(argv)
    if a.stage:
        order = [s for s in STAGES if s in a.stage]
    elif a.ci:
        order = ["audit", "tests"]
    else:
        order = ["audit", "tests", "checklist"] + (["playtest"] if a.playtest else [])
    results = {}
    for name in order:
        print("== stage: %s" % name, flush=True)
        results[name] = bool(STAGES[name](a))
        print("== %s: %s" % (name, "PASS" if results[name] else "FAIL"), flush=True)
        if not results[name] and not a.keep_going:
            break
    print("QA GATE " + ("PASS" if all(results.values()) and len(results) == len(order) else "FAIL")
          + "  " + " ".join("%s=%s" % (k, "ok" if v else "FAIL") for k, v in results.items()))
    return 0 if all(results.values()) and len(results) == len(order) else 1


if __name__ == "__main__":
    sys.exit(main())
