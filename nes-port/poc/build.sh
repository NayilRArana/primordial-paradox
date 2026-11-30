#!/usr/bin/env bash
# build.sh: build the Primordial Paradox NES PoC ROM on a Linux sandbox (Pine)
# and prove it boots by running it headless in Mesen for 300 frames, saving one
# frame as boot.png. Every step writes its outcome; the final results.txt is the
# read-back channel.
#
# Everything here is downloaded from the tool's official GitHub release/source:
#   cc65   https://github.com/cc65/cc65 (source tarball, tag V2.19, built with make)
#   Mesen  https://github.com/SourMesen/Mesen2 (release 2.1.1, Linux x64)
#
# Emulator note: Mesen2 2.1.1's Linux build crashes with `std::bad_cast` when it
# tries to open a real video device (X11/Wayland/GLX), which is what the first
# attempt (xvfb) hit. The fix that is battle tested for Mesen2 headless runs is
# SDL's own dummy video/audio drivers: SDL_VIDEODRIVER=dummy and
# SDL_AUDIODRIVER=dummy make SDL skip the host display and audio entirely, while
# emu.takeScreenshot() still captures the emulated PPU framebuffer. xvfb is kept
# as a fallback only.
set -u

CC65_TARBALL="https://github.com/cc65/cc65/archive/refs/tags/V2.19.tar.gz"
MESEN_ZIP="https://github.com/SourMesen/Mesen2/releases/download/2.1.1/Mesen_2.1.1_Linux_x64.zip"

POCDIR="$(cd "$(dirname "$0")" && pwd)"
cd "$POCDIR"

log() { echo "$*" | tee -a results.txt; }
: > results.txt
log "POCDIR=$POCDIR"
log "START $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# ---------------------------------------------------------------------------
# 1. Toolchain: cc65 from the official GitHub source tarball.
# ---------------------------------------------------------------------------
if ! command -v make >/dev/null 2>&1 || ! command -v cc >/dev/null 2>&1; then
    log "cc65 build needs make and a C compiler; trying to install build-essential"
    (apt-get update >/dev/null 2>&1 && apt-get install -y build-essential >/dev/null 2>&1) \
        || (command -v sudo >/dev/null 2>&1 && sudo -n apt-get install -y build-essential >/dev/null 2>&1) \
        || log "WARN: could not install build-essential; cc65 build may fail"
fi

CC65_DIR="$(find "$POCDIR" -maxdepth 1 -type d -name 'cc65-*' | head -1)"
if [ -n "$CC65_DIR" ] && [ -x "$CC65_DIR/bin/ca65" ]; then
    log "cc65 already built at $CC65_DIR"
else
    log "downloading cc65 V2.19 source"
    curl -fsSL "$CC65_TARBALL" -o cc65.tar.gz || log "FAIL: cc65 download"
    tar xzf cc65.tar.gz || log "FAIL: cc65 unpack"
    CC65_DIR="$(find "$POCDIR" -maxdepth 1 -type d -name 'cc65-*' | head -1)"
    if [ -n "$CC65_DIR" ]; then
        ( cd "$CC65_DIR" && make -j"$(nproc 2>/dev/null || echo 2)" >build.log 2>&1 )
        CC65_BUILD_EXIT=$?
        log "cc65 make exit $CC65_BUILD_EXIT"
        if [ "$CC65_BUILD_EXIT" -ne 0 ]; then
            log "FAIL: cc65 make"; tail -20 "$CC65_DIR/build.log" | tee -a results.txt
        else
            log "cc65 built at $CC65_DIR"
        fi
    else
        log "FAIL: cc65 source dir not found after unpack"
    fi
fi

CA65="$CC65_DIR/bin/ca65"
LD65="$CC65_DIR/bin/ld65"
log "CA65=$CA65"
log "LD65=$LD65"

# ---------------------------------------------------------------------------
# 2. Assemble and link the ROM.
# ---------------------------------------------------------------------------
log "--- assemble ---"
"$CA65" boot.s -o boot.o 2>&1 | tee -a results.txt
CA65_EXIT=${PIPESTATUS[0]}
log "ca65 exit $CA65_EXIT"

log "--- link ---"
"$LD65" -C nrom.cfg boot.o -o prg.bin 2>&1 | tee -a results.txt
LD65_EXIT=${PIPESTATUS[0]}
log "ld65 exit $LD65_EXIT"

if [ ! -f prg.bin ]; then
    log "FAIL: no prg.bin; stopping before the emulator step"
    log "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    exit 1
fi

# header.bin (16) + prg.bin (16 KB) + assets.chr (8 KB) = boot.nes (24 KB + 16).
cat header.bin prg.bin assets.chr > boot.nes
log "boot.nes bytes: $(stat -c%s boot.nes 2>/dev/null || wc -c < boot.nes)"
log "--- iNES header (first 16 bytes, hex) ---"
od -A x -t x1 -N 16 boot.nes | tee -a results.txt

# ---------------------------------------------------------------------------
# 3. Emulator: Mesen 2.1.1 (official Linux x64 release), headless testrunner.
#    SDL2 must be present (the release links it); the run uses SDL's dummy
#    drivers so no display or audio device is needed.
# ---------------------------------------------------------------------------
(apt-get update >/dev/null 2>&1)
(apt-get install -y libsdl2-2.0-0 libgl1 libgl1-mesa-dri libx11-6 libxext6 libxrender1 \
    libxrandr2 libxcursor1 libxi6 libglib2.0-0 libgobject-2.0-0 libssl3 \
    libasound2 libicu72 xvfb xauth >/dev/null 2>&1) \
    || log "WARN: could not install SDL2/GL libraries"
log "libsdl2 present: $(ldconfig -p 2>/dev/null | grep -c libSDL2 || echo 0)"

MESEN_BIN=""
for cand in "$POCDIR/mesen/Mesen" "$POCDIR/mesen/Mesen.exe"; do
    if [ -x "$cand" ]; then MESEN_BIN="$cand"; break; fi
done
if [ -z "$MESEN_BIN" ]; then
    log "downloading Mesen 2.1.1 Linux x64"
    curl -fsSL "$MESEN_ZIP" -o mesen.zip || log "FAIL: mesen download"
    unzip -q -o mesen.zip -d mesen || log "FAIL: mesen unpack"
    MESEN_BIN="$(find "$POCDIR/mesen" -type f -executable \( -iname 'Mesen' -o -iname 'Mesen.exe' \) 2>/dev/null | head -1)"
    if [ -z "$MESEN_BIN" ]; then
        MESEN_BIN="$(find "$POCDIR/mesen" -type f -executable -not -name '*.so*' -not -name '*.dll*' 2>/dev/null | head -1)"
    fi
fi
log "MESEN_BIN=$MESEN_BIN"
log "--- ldd of Mesen (dynamic deps, first 40) ---"
ldd "$MESEN_BIN" 2>&1 | head -40 | tee -a results.txt

# Mesen2 reads its config from $XDG_CONFIG_HOME/Mesen2 (else ~/.config/Mesen2).
# The settings file must enable Lua io/os access for takeScreenshot() to reach
# the disk, and Mesen2 writes/reads it UTF-8 with a BOM, so the BOM is kept.
write_mesen_settings() {
    local dir="$1"
    mkdir -p "$dir"
    printf '\xEF\xBB\xBF' > "$dir/settings.json"
    cat >> "$dir/settings.json" <<'JSON'
{ "Debug": { "ScriptWindow": { "AllowIoOsAccess": true, "AllowNetworkAccess": false, "ScriptTimeout": 60 } }, "Nes": { "RamPowerOnState": 1, "RandomizeMapperPowerOnState": false, "RandomizeCpuPpuAlignment": false } }
JSON
}
write_mesen_settings "$HOME/.config/Mesen2"
write_mesen_settings "$HOME/.config/MesenCE"
export XDG_CONFIG_HOME="$HOME/.config"
log "wrote Mesen settings (Mesen2 and MesenCE locations, UTF-8 BOM)"

# The testrunner Lua: run 300 frames, capture one frame to boot.png, then stop.
cat > capture.lua <<LUA
local frames = 0
local done = false
function onEndFrame()
  frames = frames + 1
  if frames >= 300 and not done then
    done = true
    local png = emu.takeScreenshot()
    local f = io.open("$POCDIR/boot.png", "wb")
    f:write(png)
    f:close()
    emu.stop(0)
  end
end
emu.addEventCallback(onEndFrame, emu.eventType.endFrame)
LUA
log "wrote capture.lua"

run_mesen() {
    # Strategy 1: SDL dummy drivers (no display, no audio device) plus the
    # .NET invariant-globalization mode. Mesen2 embeds a .NET (Avalonia) UI, so
    # on a minimal container without ICU the .NET runtime init can abort; the
    # invariant flag is the battle-tested fix. --enableStdout surfaces any
    # startup error instead of swallowing it.
    DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 \
    SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
        timeout 120 "$MESEN_BIN" --testrunner --enableStdout boot.nes capture.lua 2>&1 | tee -a results.txt
    return ${PIPESTATUS[0]}
}

if [ -z "$MESEN_BIN" ]; then
    log "FAIL: Mesen binary not found; skipping emulator step"
else
    log "--- run Mesen headless (300 frames, SDL dummy drivers) ---"
    run_mesen
    MESEN_EXIT=$?
    log "mesen exit $MESEN_EXIT"
fi

# Fallback: if the dummy-driver run did not produce boot.png, retry under xvfb
# (a real X server, software GL). Some builds only render through an X surface.
if [ ! -f boot.png ] && [ -n "$MESEN_BIN" ] && command -v Xvfb >/dev/null 2>&1; then
    log "boot.png not produced; retrying under xvfb (software GL)"
    XVFB_DPY=":97"
    Xvfb "$XVFB_DPY" -screen 0 640x480x24 >/dev/null 2>&1 &
    XVFB_PID=$!
    sleep 2
    DISPLAY="$XVFB_DPY" LIBGL_ALWAYS_SOFTWARE=1 DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 SDL_AUDIODRIVER=dummy \
        timeout 120 "$MESEN_BIN" --testrunner --enableStdout boot.nes capture.lua 2>&1 | tee -a results.txt
    MESEN_EXIT=${PIPESTATUS[0]}
    kill "$XVFB_PID" 2>/dev/null
    log "mesen xvfb retry exit $MESEN_EXIT"
fi

if [ -f boot.png ]; then
    log "boot.png bytes: $(stat -c%s boot.png 2>/dev/null || wc -c < boot.png)"
else
    log "FAIL: boot.png was not produced"
fi

log "--- output files ---"
ls -la boot.nes boot.png prg.bin 2>&1 | tee -a results.txt
log "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
