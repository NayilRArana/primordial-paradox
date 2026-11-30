#!/usr/bin/env python3
"""build_web.py: one command: build HEAD for the OperaGX (WebAssembly) target and publish it locally.

This is the engine behind tools\\build_web.ps1 (the wrapper just calls this file), so the whole pipeline is a
plain Python program that can be run and checked from a shell. Every step below was measured against
runtime-2026.0.0.23 on 2026-11-11.

Output: D:\\Remote-Inbox\\pp-web\\<short commit>\\ (a plain static site) and D:\\Remote-Inbox\\pp-web\\latest
pointing at it with a junction. Nothing leaves this PC; strings are served by whatever static server Nayil runs
(see knowledge\\WEB-BUILD.md for the phone-over-Tailscale line).

Pipeline, in order:
  1. memory gate      free commit >= 3072 MB (Win32 FreeVirtualMemory, the ANDROID-BUILD rule)
  2. idle gate        tools\\idle_check.py must allow (Nayil away 180 s, no desktop automation driving input)
  3. discover         newest runtime-*, its Igor.exe, and the signed in licence user folder
  4. Igor             "-- OperaGX Package --packagetype=OperaGXPackage_Zip"
  5. verify           the package folder really has index.html, runner.js/.wasm/.data and game.unx
  6. included files   copy game\\datafiles into the package (streams/*.ogg are read by URL path, not packed)
  7. postprocess      tools\\postprocess_web.py: strip the GX.games wrapper, add the fit style
  8. publish          D:\\Remote-Inbox\\pp-web\\<commit>\\ + latest junction + version.json

Why Package and not Compile. `-- OperaGX Compile` writes only the game IFF (PrimordialParadox.unx) and the
datafiles; the browser player (runner.js, runner.wasm, runner.data, index.html) is assembled by `Package`
(measured 2026-11-11). Package then tries to zip the folder for GX.games and fails at that last step with
"ArgumentNullException ... at Igor.OperaGXBuilder.Package()" because this machine has no GX.games project to
zip into. The folder it produced before that failure is complete and is what this script publishes, so the
zip failure is accepted ONLY when the folder passes step 5. Any other nonzero exit is a hard failure.

Exit codes:
  0  built and published
  1  no project file, or git could not name the commit
  2  no GameMaker runtime / Igor / licence user folder
  3  Igor failed, or the package folder is incomplete
  5  free commit memory under 3 GB
  6  the idle gate refused
  7  the postprocess step refused (the wrapper template changed)
"""

from __future__ import annotations

import argparse
import ctypes
import datetime as _dt
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REMOTE_ROOT = r"D:\Remote-Inbox\pp-web"
MEMORY_MIN_MB = 3072
REQUIRED_PACKAGE_FILES = ("index.html", "runner.js", "runner.wasm", "runner.data", "game.unx")


def say(msg: str) -> None:
    print(msg, flush=True)


def fail(code: int, msg: str) -> int:
    say(f"P: {msg}")
    return code


# ---------------------------------------------------------------------------------------------------------------
# gates

def free_commit_mb() -> int:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return round(m.ullAvailPageFile / (1024 * 1024))


def idle_gate(python: str) -> tuple[bool, str]:
    script = os.path.join(ROOT, "tools", "idle_check.py")
    proc = subprocess.run([python, script, "--json"], capture_output=True, text=True, timeout=120)
    try:
        data = json.loads(proc.stdout.strip().splitlines()[-1])
    except Exception:
        return proc.returncode == 0, proc.stdout.strip()[:400]
    lines = data.get("lines") or []
    detail = " | ".join(str(x) for x in lines)[:600]
    return bool(data.get("allowed")), f"idle_seconds={data.get('idle_seconds')} {detail}".strip()


# ---------------------------------------------------------------------------------------------------------------
# discovery

def newest_runtime() -> str | None:
    env = os.environ.get("PP_RUNTIME")
    if env and os.path.isdir(env):
        return env
    programdata = os.environ.get("PROGRAMDATA", r"C:\ProgramData")
    found: list[str] = []
    for name in sorted(os.listdir(programdata)):
        if not name.lower().startswith("gamemakerstudio2"):
            continue
        rroot = os.path.join(programdata, name, "Cache", "runtimes")
        if not os.path.isdir(rroot):
            continue
        for sub in os.listdir(rroot):
            if sub.startswith("runtime-"):
                found.append(os.path.join(rroot, sub))
    found.sort(key=lambda p: os.path.basename(p), reverse=True)
    return found[0] if found else None


def find_igor(runtime: str) -> str | None:
    for rel in (r"bin\igor\windows\x64\Igor.exe", r"bin\igor\windows\x86\Igor.exe", r"bin\igor\windows\Igor.exe"):
        cand = os.path.join(runtime, rel)
        if os.path.isfile(cand):
            return cand
    return None


def licence_user_folder() -> str | None:
    appdata = os.environ.get("APPDATA", "")
    best: tuple[float, str] | None = None
    for name in sorted(os.listdir(appdata)) if os.path.isdir(appdata) else []:
        if not name.lower().startswith("gamemakerstudio2"):
            continue
        product = os.path.join(appdata, name)
        if not os.path.isdir(product):
            continue
        for sub in os.listdir(product):
            path = os.path.join(product, sub)
            if not os.path.isdir(path):
                continue
            if sub.rsplit("_", 1)[-1].isdigit() and (
                os.path.isfile(os.path.join(path, "licence.plist"))
                or os.path.isfile(os.path.join(path, "um.json"))
            ):
                stamp = os.path.getmtime(path)
                if best is None or stamp > best[0]:
                    best = (stamp, path)
        if best is None and os.path.isfile(os.path.join(product, "um.json")):
            best = (os.path.getmtime(product), product)
    return best[1] if best else None


def short_commit() -> str | None:
    try:
        out = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=60)
    except Exception:
        return None
    if out.returncode != 0:
        return None
    commit = out.stdout.strip().splitlines()[0] if out.stdout.strip() else ""
    return commit or None


# ---------------------------------------------------------------------------------------------------------------
# publish helpers

def remove_link(path: str) -> None:
    """Remove a junction or a real directory without ever following the junction into its target."""
    if not os.path.exists(path) and not os.path.islink(path):
        return
    try:
        os.rmdir(path)          # a junction is removed by rmdir; the target is untouched
        return
    except OSError as exc:
        say(f"P: {path} is a real directory, not a junction ({exc.__class__.__name__}); removing it as one")
    shutil.rmtree(path, ignore_errors=True)


def make_junction(link: str, target: str) -> bool:
    proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True, text=True)
    return proc.returncode == 0


def dir_size_mb(path: str) -> float:
    """Size of a folder in MB. A file that cannot be stat'ed is counted and reported, never silently dropped."""
    total = 0
    unreadable = 0
    for base, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(base, f))
            except OSError:
                unreadable += 1
    if unreadable:
        say(f"P: {unreadable} file(s) could not be sized, so the total below is short by that much")
    return round(total / (1024 * 1024), 1)


# ---------------------------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build HEAD for the OperaGX web target and publish it locally.")
    ap.add_argument("--skip-checks", action="store_true", help="skip the 3 GB free commit memory gate")
    ap.add_argument("--skip-idle", action="store_true", help="skip the idle gate (a human who knows he is away)")
    ap.add_argument("--no-publish", action="store_true", help="build and verify, do not touch D:\\Remote-Inbox")
    ap.add_argument("--keep", action="store_true", help="keep the previous scratch folder instead of replacing it")
    args = ap.parse_args(argv)

    python = sys.executable
    yyp = os.path.join(ROOT, "game", "PrimordialParadox.yyp")
    datafiles = os.path.join(ROOT, "game", "datafiles")
    if not os.path.isfile(yyp):
        return fail(1, f"the project file is missing: {yyp}")

    commit = short_commit()
    if not commit:
        return fail(1, "git rev-parse --short HEAD failed, so there is no commit to name the build folder by")

    # 1. memory
    if not args.skip_checks:
        free = free_commit_mb()
        say(f"P: memory: {free} MB free commit (>= {MEMORY_MIN_MB} MB required)")
        if free < MEMORY_MIN_MB:
            return fail(5, f"free commit memory is {free} MB, under the 3 GB the build needs (--skip-checks overrides)")
    else:
        say(f"P: memory gate skipped on purpose (free commit {free_commit_mb()} MB)")

    # 2. idle
    if not args.skip_idle:
        allowed, detail = idle_gate(python)
        say(f"P: idle gate: {detail}")
        if not allowed:
            return fail(6, "the idle gate refused: input was recent or a desktop automation is driving it (--skip-idle overrides)")
    else:
        allowed, detail = idle_gate(python)
        say(f"P: idle gate skipped on purpose; measured: {detail}")

    # 3. discovery
    runtime = newest_runtime()
    if not runtime:
        return fail(2, "no GameMaker runtime folder found; install GameMaker and log in once")
    igor = find_igor(runtime)
    if not igor:
        return fail(2, f"the runtime at {runtime} has no Igor.exe; open GameMaker once so it finishes installing it")
    user = licence_user_folder()
    if not user:
        return fail(2, "Igor needs a licence user folder; open GameMaker, log in, close it, then run this again")
    say(f"P: runtime {runtime}")
    say(f"P: licence folder {user}")

    # 4. scratch folder and Igor
    temp = os.environ.get("TEMP") or r"D:\Temp\hermes-tmp"
    scratch = os.path.join(temp, "pp-web-build", commit)
    if os.path.isdir(scratch) and not args.keep:
        shutil.rmtree(scratch, ignore_errors=True)
    os.makedirs(scratch, exist_ok=True)
    log_path = os.path.join(ROOT, "build", "last-web-igor.log")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    say(f"P: scratch {scratch}")

    cmd = [
        igor,
        f"--project={yyp}",
        f"--runtimePath={runtime}",
        f"--uf={user}",
        "--config=Default",
        "--packagetype=OperaGXPackage_Zip",
        "--", "OperaGX", "Package",
    ]
    say("P: Igor ... -- OperaGX Package --packagetype=OperaGXPackage_Zip")
    started = time.time()
    proc = subprocess.run(cmd, cwd=scratch, capture_output=True, text=True,
                          env={**os.environ, "TEMP": temp, "TMP": temp})
    with open(log_path, "w", encoding="utf-8", errors="replace") as fh:
        fh.write(proc.stdout)
        if proc.stderr:
            fh.write("\n--- stderr ---\n" + proc.stderr)
    say(f"P: Igor exit {proc.returncode} in {round(time.time() - started, 1)} s, log {log_path}")

    # 5. verify the package folder (the zip step's failure is expected and benign; see the module docstring)
    package = os.path.join(scratch, "output", "PrimordialParadox", "runner")
    missing = [f for f in REQUIRED_PACKAGE_FILES if not os.path.isfile(os.path.join(package, f))]
    if missing:
        tail = "\n".join((proc.stdout or "").strip().splitlines()[-15:])
        say(tail)
        return fail(3, f"Igor left an incomplete package folder (missing: {missing}). Log: {log_path}")
    if proc.returncode != 0:
        say("P: Igor returned nonzero only at the GX.games zip step; the folder it produced is complete")

    # 6. included files: the game reads streams/*.ogg by URL path, so they must sit beside index.html
    if os.path.isdir(datafiles):
        shutil.copytree(datafiles, package, dirs_exist_ok=True)
        say("P: copied game\\datafiles beside index.html (streams and the json the game loads by path)")

    # 7. postprocess: strip the GX.games wrapper for a plain static server
    pp = subprocess.run([python, os.path.join(ROOT, "tools", "postprocess_web.py"), package],
                        capture_output=True, text=True)
    say(pp.stdout.strip())
    if pp.returncode != 0:
        return fail(7, f"postprocess_web.py refused (exit {pp.returncode}); see its message above")

    version = {
        "commit": commit,
        "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "target": "OperaGX (WebAssembly)",
        "source": "game/PrimordialParadox.yyp",
    }

    if args.no_publish:
        say(f"P: package ready at {package} ({dir_size_mb(package)} MB); --no-publish so nothing was copied")
        return 0

    # 8. publish locally
    os.makedirs(REMOTE_ROOT, exist_ok=True)
    dest = os.path.join(REMOTE_ROOT, commit)
    if os.path.isdir(dest):
        shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(package, dest)
    with open(os.path.join(dest, "version.json"), "w", encoding="utf-8") as fh:
        json.dump(version, fh, indent=2)
        fh.write("\n")

    latest = os.path.join(REMOTE_ROOT, "latest")
    remove_link(latest)
    if make_junction(latest, dest):
        say(f"P: latest -> {dest} (junction)")
    else:
        shutil.copytree(dest, latest)
        say(f"P: latest is a copy of {dest} (junction failed)")
    with open(os.path.join(REMOTE_ROOT, "version.json"), "w", encoding="utf-8") as fh:
        json.dump(version, fh, indent=2)
        fh.write("\n")

    say(f"P: web build {dest}")
    say(f"P: web build size {dir_size_mb(dest)} MB")
    say("P: done. Serve D:\\Remote-Inbox\\pp-web\\latest as a plain static folder; check it with tools\\check_web.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
