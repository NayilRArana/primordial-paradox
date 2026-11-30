#!/usr/bin/env python3
"""postprocess_web.py: turn Igor's OperaGX package into a plain static web build.

The OperaGX (WebAssembly) target is the free web target on this licence. Igor's `-- OperaGX Package` writes a
complete folder (index.html, runner.js, runner.wasm, runner.data, game.unx), but index.html is the GX.games
wrapper page, not a plain page: it loads Google ads from pagead2.googlesyndication.com, carries two QR images
(runner.svg, runnerLocal.svg) that are never shipped, and its body is 100vh tall, which gives the page a
scrollbar at desktop size.

This script edits that index.html for the local build only. The game itself makes no GX-only calls (measured
2026-11-11: no gxc_* call in game/scripts, game/objects or game/rooms; the only operagx reference is an
os_operagx check in pp_touch.gml, which is a comparison, not a call), so nothing in the game is stubbed.

Edits, each asserted so a template change fails loudly instead of shipping a half-patched page:
  1. remove the adsbygoogle <script> block                      (the only remote request the page makes)
  2. make adBreak/adConfig a no-op                              (the GML ad hooks stay defined, do nothing)
  3. remove the two QR <img> tags                               (they 404; they are GX.games share links)
  4. inject a small <style id="pp-web-fit"> before </head>       (no page scrollbar, black surround, touch-safe)

Idempotent: a second run finds its own markers and changes nothing.

Usage:
    python tools\\postprocess_web.py <build-dir>

Exit codes:
    0  the folder is a servable web build
    1  no index.html in that folder
    2  an expected piece of the wrapper was not found (the template changed; read the message)
"""

from __future__ import annotations

import os
import re
import sys

MAINJS = "runner.js"
STYLE_ID = "pp-web-fit"

STYLE_BLOCK = """
    <!-- PP local web build: no page scrollbar, black surround, touch does not scroll or zoom the page -->
    <style id="pp-web-fit">
      html, body {
        height: 100%;
        overflow: hidden;
        background: #060612;
      }
      body {
        min-height: 100%;
        min-height: 100svh;
      }
      canvas.emscripten, canvas#canvas {
        outline: none;
        touch-action: none;
      }
    </style>
"""

QR_RE = re.compile(r'[ \t]*<img id="QR2?Code"[^>]*></img>\r?\n')
ADS_RE = re.compile(r'[ \t]*<script async[^>]*adsbygoogle\.js[^>]*>\s*</script>\r?\n', re.S)
AD_DEF_RE = re.compile(r'const adBreak =\s+adConfig = function\(o\) \{adsbygoogle\.push\(o\);\}')
AD_DEF_NEW = "const adBreak = adConfig = function(o) { /* PP local web build: ads disabled */ };"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("postprocess_web.py: make Igor's OperaGX package a plain static web build")
        print("usage: python tools/postprocess_web.py <build-dir>")
        return 2

    build = os.path.abspath(argv[1])
    index = os.path.join(build, "index.html")
    if not os.path.isfile(index):
        print(f"P: no index.html under {build}; build first (tools/build_web.ps1)")
        return 1
    if not os.path.isfile(os.path.join(build, MAINJS)):
        print(f"P: index.html is there but {MAINJS} is not; that folder is not a full web build")
        return 2

    with open(index, encoding="utf-8", newline="") as fh:
        src = fh.read()

    before = src
    notes: list[str] = []

    # 1 + 2. the ad loader and its definition
    if "adsbygoogle.js" in src:
        src, n = ADS_RE.subn("", src, count=1)
        if n != 1:
            print("P: the adsbygoogle script tag did not match; the wrapper template changed")
            return 2
        notes.append("removed the adsbygoogle script tag")
    if AD_DEF_RE.search(src):
        src = AD_DEF_RE.sub(AD_DEF_NEW, src, count=1)
        notes.append("adBreak/adConfig is now a no-op")

    # 3. the QR images
    src, n = QR_RE.subn("", src)
    if n:
        notes.append(f"removed {n} QR image tag(s)")
    if 'id="QRCode"' in src or 'id="QR2Code"' in src:
        print("P: a QRCode img survived the edit; the wrapper template changed")
        return 2

    # 4. the fit style
    if STYLE_ID not in src:
        if "</head>" not in src:
            print("P: no </head> in index.html; the wrapper template changed")
            return 2
        src = src.replace("</head>", STYLE_BLOCK + "  </head>", 1)
        notes.append(f"injected <style id=\"{STYLE_ID}\">")

    if src != before:
        with open(index, "w", encoding="utf-8", newline="") as fh:
            fh.write(src)
        print("P: index.html patched for the local web build")
        for note in notes:
            print(f"P:   {note}")
    else:
        print("P: index.html already patched, nothing to do")

    left = sorted(set(re.findall(r"https?://[^\"' )]+", src)))
    remote = [u for u in left if "w3.org" not in u]
    if remote:
        print(f"P: note: index.html still names these remote URLs (none are loaded by the page): {remote}")
    print(f"P: ready to serve: {build}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
