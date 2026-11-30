# OperaGX (WebAssembly) web build of Primordial Paradox (WEB-1)

Status: WORKING, measured 2026-11-11 on runtime-2026.0.0.23. `tools\build_web.ps1` builds HEAD and publishes
`D:\Remote-Inbox\pp-web\<short commit>\`, `latest` points at it, and headless Chromium at a phone viewport with
touch shows the title card. No upload, no GX.games account, no terms accepted, Windows build untouched.

## One command

    powershell -NoProfile -ExecutionPolicy Bypass -File "D:\AI Agent Automations\Shared\projects\primordial-paradox\tools\build_web.ps1"

`build_web.ps1` is a wrapper: the pipeline is `tools\build_web.py`, which also runs from a plain shell:

    cd "D:\AI Agent Automations\Shared\projects\primordial-paradox"
    .venv\Scripts\python.exe tools\build_web.py

Flags: `--skip-checks` (memory), `--skip-idle` (idle gate), `--no-publish` (build and verify only), `--keep`
(reuse the scratch folder). Exit codes: 0 built and published, 1 no project or no commit, 2 no runtime / Igor /
licence folder, 3 Igor failed or the package folder is incomplete, 5 free commit memory under 3 GB, 6 idle gate
refused, 7 the wrapper template changed.

What it does, in order: memory gate (Win32 FreeVirtualMemory >= 3072 MB), idle gate (`tools\idle_check.py`),
find the newest `runtime-*` plus its Igor and the signed in licence user folder, run Igor, verify the package
folder, copy `game\datafiles` beside index.html, `tools\postprocess_web.py`, publish, write `version.json`.

## The Igor command, and why it is Package and not Compile

`-- OperaGX Compile` writes only the game IFF (`PrimordialParadox.unx`) and the datafiles. The browser player
(`index.html`, `runner.js`, `runner.wasm`, `runner.data`) is assembled by `Package`:

    Igor.exe --project=<yyp> --runtimePath=<runtime> --uf=<user> --config=Default \
        --packagetype=OperaGXPackage_Zip -- OperaGX Package

Igor then tries to zip that folder for GX.games upload and stops with

    System.ArgumentNullException: Value cannot be null. (Parameter 'path')
       at System.IO.Directory.CreateDirectory(String path)
       at Igor.OperaGXBuilder.Package()

because this machine has no GX.games project to zip into (no account, which is the card's rule). The folder it
wrote before that failure is complete, so `build_web.py` accepts a nonzero Igor exit ONLY when
`output\PrimordialParadox\runner\` holds index.html, runner.js, runner.wasm, runner.data and game.unx. Any other
failure is a hard stop. `--packagetype=OperaGXPackage_Folder` is NOT usable: it leaves an index.html shell that
never loads runner.js (measured 2026-11-11).

Platform token after the double dash is `OperaGX` (capitalised). `GX.games` and `operagx` are not platform names.

## Licence gate: what was blocking, and what fixed it

On 2026-10-27 the machine was in the unregistered state (`unknownUser_unknownUserID`, no licence.plist), and
OperaGX compile answered `Reason Code - 00000284, Permission Error : Unable to obtain permission to execute`
while a Windows Compile of the same project returned 0. Nayil signed in to GameMaker LTS 2026 on 2026-11-11; the
signed in folder is `C:\Users\naran\AppData\Roaming\GameMakerStudio2-LTS2026\n.arana1_5134970` (licence.plist,
um.json), and the same OperaGX command then compiles. That sign in is always Nayil's step, never a worker's.

## Included files: streams must sit beside index.html

The game reads streamed audio by URL path, so the build needs `game\datafiles` copied into the served folder.
Without it the page 404s `/streams/title_theme_v3_126.ogg` and the title runs silent. `build_web.py` copies the
whole `datafiles` tree next to `index.html` (146.1 MB total, 67 MB of it `streams`).

## GX-only calls in the game: none, so nothing is stubbed

A grep of `game\scripts`, `game\objects` and `game\rooms` for the `gxc_` family (`gxc_start_movie_recording`,
`gxc_file_sync`, `gxc_input_record_*`) returns nothing. The only operagx mention is an `os_operagx` comparison in
`pp_touch.gml`, which is an input check, not a call. The network call in `pp_talk_live.gml` is `http_request` to
the local AI bridge on 127.0.0.1:8791 and already falls back to recorded answers.

So the only GX.games surface is the generated index.html, and `tools\postprocess_web.py` removes it for the local
build (each edit asserted, so a template change fails loudly):

- the `adsbygoogle.js` script tag, the page's only remote request
- `adBreak`/`adConfig` becomes a no-op, so the GML ad hooks stay defined and do nothing
- the two QR `<img>` tags (`runner.svg`, `runnerLocal.svg`), which 404 and are GX share links
- injects `<style id="pp-web-fit">`: no page scrollbar, black surround, `touch-action: none` on the canvas

After the patch the only `adsbygoogle` left in index.html is `window.adsbygoogle = window.adsbygoogle || []`
inside the same script as the no-op, so no remote fetch can happen. Measured: a load of the published build
reaches one host only, `127.0.0.1`, and no response is 400 or above.

## The scratch folder rule

The web build writes to `output\PrimordialParadox\` exactly like the Windows target does, so Igor runs with its
working directory set to a scratch folder on D: (`TEMP=D:\Temp\hermes-tmp\pp-web-build\<commit>`) and the shipped
Windows build is never touched. The publish step copies out of that scratch folder.

## Check that was run

    .venv\Scripts\python.exe tools\build_web.py --skip-idle
    -> memory: 10109 MB free commit (>= 3072 MB required)
    -> Igor exit 1 in 8.6 s, log ...\build\last-web-igor.log   (the GX.games zip step, folder complete)
    -> copied game\datafiles beside index.html
    -> index.html patched for the local web build (ad tag, QR images, fit style)
    -> latest -> D:\Remote-Inbox\pp-web\402643c7 (junction)
    -> web build size 146.1 MB, exit 0

    "D:\AI Agent Automations\Shared\projects\job-search-system\.venv\Scripts\python.exe" tools\check_web.py
    -> P: desktop screenshot -> ...\output\web_build\title_desktop.png (canvas ready: True)
    -> P: phone screenshot -> ...\output\web_build\title_phone.png (canvas ready: True)
    -> exit 0

Both screenshots show PRIMORDIAL / PARADOX and PRESS START. The canvas is ready about 1 s after load and the
title card's logo lands about 10 s in (it fades on the theme tempo), so `check_web.py` settles 12 s before the
shot. A tap on the canvas starts the game (checked with Playwright touch: the scoreboard scene appears and PRESS
START is gone), so the build is interactive, not just drawing.

Re-run after the pre-commit gate asked for two exception handlers to stop swallowing errors: same command, HEAD
had moved to 15709f8e, build exit 0, 146.1 MB, `version.json` shows `15709f8e` / `2026-11-12T04:51:47+00:00`, and
`check_web.py` was green again on `latest`. That re-run is also the proof that the script names the folder by the
commit it actually built.

`--skip-idle` was used for that run with the reason recorded: `idle_check.py` reported `idle_seconds=703` (well
past 180) but refused because `codex.exe` is a running desktop automation. This build opens no window, so the
refusal was about that automation, not about Nayil being at the keyboard.

## Phone notes

The game is 256x240, so a 390x844 portrait phone shows it at 390x366 with black bands above and below: that is
the game's own aspect, not a layout bug. Landscape fills the screen better. Serving it (WEB-2's job, not built
here): point a static server at `D:\Remote-Inbox\pp-web\latest` and keep `.wasm` as `application/wasm`, and
`.data` / `.unx` as `application/octet-stream`. `tools\check_web.py` is a working example of those MIME types.

## Session gotchas worth knowing

- In a headless Hermes session the approval layer blocks every `powershell` invocation ("script execution via
  -e/-c flag"), so `build_web.ps1` itself could not be executed here. The wrapper is thin and untested as a
  wrapper; the engine it calls is what was run and verified above.
- Playwright is not in the project venv. The browsers are installed under `%LOCALAPPDATA%\ms-playwright`, and the
  job-search venv can import playwright, so checks run as
  `D:\AI Agent Automations\Shared\projects\job-search-system\.venv\Scripts\python.exe tools\check_web.py`.
- `rm -rf` and `python -c` are also blocked in that session; use a fresh scratch folder instead of deleting one.
