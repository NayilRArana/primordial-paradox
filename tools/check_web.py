#!/usr/bin/env python3
"""check_web.py: load a built OperaGX web build in headless Chromium and screenshot the title screen.

WEB-1's check. Serves the build folder from a plain static server on 127.0.0.1, loads it once at desktop size and
once at a phone viewport with touch enabled, and saves both screenshots under output\\web_build\\. The game itself
makes no GX-only calls (measured 2026-10-27), so a plain static server is enough: no GX.games wrapper is needed and
nothing is stubbed.

Uses Playwright. If the import is missing it falls back to driving the installed Chrome/Edge headless with a raw
--screenshot (desktop only; the touch phone viewport needs Playwright and is skipped with a warning).

Usage:
    python tools\\check_web.py                          serve D:\\Remote-Inbox\\pp-web\\latest and screenshot
    python tools\\check_web.py <build-dir>              serve a specific build folder
    python tools\\check_web.py --port 8123 <build-dir>  serve on a specific port

Exit codes:
    0  both screenshots written
    1  the build folder is missing or has no index.html
    2  the game never showed a canvas within the 30 s budget
    3  no browser could be launched at all
"""

from __future__ import annotations

import argparse
import http.server
import os
import socket
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BUILD = r"D:\Remote-Inbox\pp-web\latest"
OUT_DIR = os.path.join(ROOT, "output", "web_build")
LOAD_BUDGET_S = 30.0
# The title card is not on screen the frame the canvas appears: pp_title fades the world in and the logo
# shimmers on the theme's tempo (126 bpm, title_timing.json), landing about 10 s after boot. 12 s of settle
# puts the shot on the title card itself, still inside the 30 s budget.
SETTLE_S = 12.0


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def serve(build_dir: str, port: int) -> http.server.ThreadingHTTPServer:
    os.chdir(build_dir)
    handler = http.server.SimpleHTTPRequestHandler
    handler.extensions_map.update({".wasm": "application/wasm", ".data": "application/octet-stream"})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def canvas_ready(page) -> bool:
    """True once the game canvas is shown (the index.html flips it from display:none when loading is done)."""
    try:
        shown = page.evaluate(
            "() => { const c = document.getElementById('canvas');"
            " if (!c) return false; const s = getComputedStyle(c);"
            " return s.display !== 'none' && c.width > 0 && c.height > 0; }"
        )
        return bool(shown)
    except Exception:
        return False


def shot_playwright(build_dir: str, port: int, out_dir: str) -> int:
    from playwright.sync_api import sync_playwright

    server = serve(build_dir, port)
    url = f"http://127.0.0.1:{port}/"
    code = 0
    try:
        with sync_playwright() as p:
            browser = None
            for launch in (
                lambda: p.chromium.launch(channel="chrome", headless=True),
                lambda: p.chromium.launch(headless=True),
            ):
                try:
                    browser = launch()
                    break
                except Exception:
                    continue
            if browser is None:
                print("P: no chromium (Playwright) could launch")
                return 3

            shots = [
                ("desktop", {"viewport": {"width": 1280, "height": 720}}),
                ("phone", {
                    "viewport": {"width": 390, "height": 844},
                    "is_mobile": True,
                    "has_touch": True,
                    "device_scale_factor": 2,
                }),
            ]
            for name, ctx_kwargs in shots:
                context = browser.new_context(**ctx_kwargs)
                page = context.new_page()
                page.goto(url, wait_until="domcontentloaded")
                deadline = time.time() + LOAD_BUDGET_S
                while time.time() < deadline and not canvas_ready(page):
                    time.sleep(0.5)
                time.sleep(SETTLE_S)
                path = os.path.join(out_dir, f"title_{name}.png")
                page.screenshot(path=path)
                ok = canvas_ready(page)
                print(f"P: {name} screenshot -> {path} (canvas ready: {ok})")
                if not ok:
                    code = 2
                context.close()
            browser.close()
    finally:
        server.shutdown()
    return code


def shot_fallback_chrome(build_dir: str, port: int, out_dir: str) -> int:
    """Playwright is missing: drive an installed Chrome/Edge headless. Desktop viewport only."""
    chrome = None
    for candidate in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.isfile(candidate):
            chrome = candidate
            break
    if chrome is None:
        print("P: no browser (Playwright and Chrome/Edge are both missing)")
        return 3

    server = serve(build_dir, port)
    url = f"http://127.0.0.1:{port}/"
    path = os.path.join(out_dir, "title_desktop.png")
    try:
        result = subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
             f"--window-size=1280,720", f"--virtual-time-budget={int(LOAD_BUDGET_S * 1000)}",
             f"--screenshot={path}", url],
            capture_output=True, text=True, timeout=int(LOAD_BUDGET_S + 20),
        )
        print(f"P: (fallback, no touch viewport) desktop screenshot -> {path} (exit {result.returncode})")
        return 0 if (result.returncode == 0 and os.path.isfile(path)) else 2
    finally:
        server.shutdown()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Screenshot a built OperaGX web build in headless Chromium.")
    parser.add_argument("build_dir", nargs="?", default=DEFAULT_BUILD)
    parser.add_argument("--port", type=int, default=0, help="static server port (0 = pick a free one)")
    args = parser.parse_args(argv)

    build_dir = os.path.abspath(args.build_dir)
    if not os.path.isfile(os.path.join(build_dir, "index.html")):
        print(f"P: no index.html under {build_dir}; build first (tools\\build_web.ps1)")
        return 1

    os.makedirs(OUT_DIR, exist_ok=True)
    port = args.port or free_port()

    try:
        import playwright  # noqa: F401
        return shot_playwright(build_dir, port, OUT_DIR)
    except ImportError:
        print("P: playwright is not installed; using the Chrome/Edge headless fallback (no touch phone viewport)")
        return shot_fallback_chrome(build_dir, port, OUT_DIR)


if __name__ == "__main__":
    sys.exit(main())
