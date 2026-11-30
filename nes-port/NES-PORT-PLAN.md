# NES port plan: Primordial Paradox

Written 2026-10-27 by the research lane (card t_04eb7111). Goal, from Nayil: prepare a
port of Primordial Paradox to a real NES ROM that plays in an emulator; compromises are
fine. Everything here is a recommendation with a reason; the booting proof of concept lives
in `poc/` beside this file and is the first milestone already done.

The one sentence version: keep the NES-constrained art and the game logic, drop the live AI
and the audio render pipeline, ship on a Konami VRC6 mapper so the VRC6 music survives, and
build with cc65.

## 1. Toolchain: cc65 (ca65 + neslib), not llvm-mos-sdk

Pick cc65. Reasons:

- The proof of concept in `poc/` is already ca65 (`boot.s`, `nrom.cfg`), so the toolchain
  choice is the one the milestone proves rather than a new bet.
- ca65 is a mature macro assembler with first class NES support; ld65 links a NES memory map
  (PRG, CHR, vectors) directly, as `poc/nrom.cfg` shows.
- neslib (Shiru's library) supplies the runtime the port actually needs: controller reading,
  the sprite and nametable helpers, and FamiTone2 for music, all proven on NES hardware.
- The project's own rules are already written against a 6502-era chip: `tools/nes_check.py`
  and `tools/nes_audit_all.py` enforce the Ricoh 2C02 limits (8x8 tiles, 3 colours plus
  backdrop per 16x16 area, 25 colours per frame), so the art side of the toolchain is set.

llvm-mos-sdk is the stronger choice when the goal is modern C or C++ on the 6502, but this
port is small enough that hand assembly plus optional cc65 C is simpler, and the NES-specific
libraries (neslib, FamiTone2) are written for the cc65 toolchain, not llvm-mos. That tips the
decision to cc65 with no real downside.

## 2. Mapper: VRC6 (mapper 24), with MMC3 as the documented fallback

Recommend VRC6, mapper 24 (Konami). Reason, in Nayil's own framing: it keeps the VRC6 music
in emulators. The game's scores are already written and checked as 2A03 plus VRC6
(`tools/arrange.py` carries a "2A03 plus VRC6 limits" check), so the extra three channels the
VRC6 chip adds (two pulse, one sawtooth) are part of the music, not an optional flourish.
Running on mapper 24 means the emulator presents those channels and the tracks sound as
composed.

Trade-off, stated plainly: a VRC6 cart needs a VRC6 chip or a compatible reproduction, so a
physical cartridge is harder than on a common mapper. If reproducing on real 2A03 hardware
matters more than the music, fall back to MMC3 (mapper 4): it is the standard mapper for real
hardware, has scanline IRQs for status-bar splits, and drops the VRC6 audio channels, so the
scores are re-arranged to the five 2A03 channels (two pulse, triangle, noise, DMC).

Recommendation: build for VRC6 mapper 24 now (the goal is an emulator ROM), and keep the
music data separated from the game code so an MMC3 build only swaps the audio engine, not the
tunes.

## 3. Memory budget

Target for the vertical slice on VRC6 (mapper 24):

- PRG-ROM: 128 KB (16 x 8 KB banks). 8 KB banks are the VRC6 granularity. Enough for the
  code, the compressed text, the choice trees, and the music data. The NROM proof uses 16 KB;
  that is the booting floor, not the ceiling.
- CHR-ROM: 64 KB in 1 KB banks, or 8 KB CHR-RAM. Preference: 8 KB CHR-RAM, loaded by the
  code from PRG when a room or a fight changes its tiles, because the game streams tiles
  per area (ship, quay, battle backgrounds, characters) and CHR-RAM avoids pre-packing every
  bank. CHR-ROM in 1 KB banks is the alternative when runtime tile upload proves too slow.
- CPU RAM: 2 KB built in, plus 8 KB WRAM on the mapper. WRAM holds the battle state, the
  dialogue and choice-tree position, and the save slot. The built-in 2 KB alone is not enough
  for a JRPG battle plus a talk tree, so WRAM is a requirement, not a nice to have.

The budget is a recommendation, not a measurement: the proof only proves NROM (16 KB PRG,
8 KB CHR, 2 KB RAM). The numbers above are what the slice's content (one area, one fight,
the title, the music) is expected to need.

## 4. What ports as-is, what changes

Ports as-is:

- Free 8-direction movement. The game already moves the hero in pixels in eight directions
  at `PP_WALK_SPEED` (120 px/s) with wall sliding and a 3 px corner nudge (card PP-FREE-MOVE).
  That maps straight onto the NES: a 16x16 pixel hero, per-frame position update, tile
  collision read from the map. No redesign.
- Tile maps. The world is tile based at 16x16, one screen 16 tiles wide by 15 tall (256x240).
  That is the NES nametable scale directly; each room is a nametable plus an attribute table.
- Battles. The game is already a first-person menu fight (PACING-AND-CUTSCENES: "random
  encounters into a first person menu fight") with visible enemies on the map. The NES keeps
  the same structure: menu, target, turn order, damage.
- The NES art. Every shipped art source under `game/sprites_src/` already passes
  `tools/nes_audit_all.py` (192 files, 0 gated failures at last run). The title logo, the
  character and enemy sheets, and the battle backgrounds are already drawn to the PPU rules,
  so they port by re-packing their 8x8 tiles into CHR, which `poc/gen_assets.py` does for the
  title logo as the first step of the pipeline.

Changes:

- Live AI talk becomes prewritten choice trees. Today a talk fight sends the player's typed
  line to `tools/ai_bridge.py` on the PC, which answers with a verdict (persuaded, unmoved,
  angered) and a WILL delta. The NES has no model and no mic, so the talk fight becomes a
  menu of fixed dialogue options, each mapped to the same verdict and WILL delta through the
  existing `data/talk/sailor_judge.json` map. The NPC's replies are prewritten script lines,
  not model output. The WILL-bar mechanic is unchanged.
- Fewer animation frames. The 8-direction walk is already 2 frames per direction; the battle
  and title animations are cut to what fits the CHR and CPU budget. Fade layers (the title
  scene's many `_fade1.._fade4` PNGs) collapse to palette swaps instead of separate art.
- Compressed text. Dialogue is a dictionary of lines with a fixed charset, compressed so the
  full script fits in PRG. The reply lines today are at most three NES text lines already
  (the ai_bridge contract), so the text width is already close to the NES text box.

## 5. Music path

The source songs are Dn-FamiTracker tracks (Nayil's originals; the repo holds their MIDI and
score exports, not the tracker files). The path to the ROM is:

1. Dn-FamiTracker -> FamiStudio, to re-author or import the tracks in a tool that exports
   NES engines.
2. FamiStudio -> FamiTone2 export (FamiStudio writes FamiTone2-compatible data), or import
   the songs straight into FamiTone2.
3. FamiTone2 (assembly, runs on the 2A03 and, in the VRC6 build, the VRC6 channels) is linked
   into the cc65 build and plays from PRG data.

The proof's tune is a small hand-written 2A03 loop in `poc/boot.s` (pulse 1 melody over a
triangle bass), which is a place-holder for FamiTone2, not the final engine.

## 6. Asset pipeline (palettes and CHR export)

From the existing NES-constrained art to ROM:

1. Read the source PNGs under `game/sprites_src/` (already guaranteed by
   `tools/nes_audit_all.py` to obey the PPU rules).
2. Deduplicate the 8x8 tiles and pack them into CHR banks; `poc/gen_assets.py` is the first
   version of this step and proves it on the title logo (115 unique tiles).
3. Build the nametable (960 bytes) and attribute table (64 bytes) per room, and the 32-byte
   palette, using the project's own palette data (`data/nes_palette.json` for the 2C02
   colours, `data/scene_palettes.json` and `data/palettes/` for the per-scene choices).
4. Emit `.incbin` binaries the ca65 source includes, exactly as `poc/boot.s` includes
   `palette.bin` and `nametable.bin`.

The palette step is where the existing rules pay off: `tools/nes_check.py` already enforces
the 4-colours-per-16x16-area and 25-colours-per-frame limits, so a sheet that passes the
audit is a sheet that fits the PPU, and the pipeline is a packer, not a re-painter.

## 7. Milestones, ending in the vertical slice

- M1 (done, this card): toolchain and a booting ROM. `poc/boot.s` boots to a title screen
  built from the PP title logo and plays a short 2A03 tune; built on Pine with cc65 and
  proven headless in Mesen for 300 frames. This proves the toolchain, the asset packer, and
  the emulator run end to end.
- M2: title screen and music engine. Replace the hand tune with FamiTone2 playing the real
  title theme, and add the title scene's layers (sky, clouds, road) as nametable updates.
- M3: first area and movement. One room's tile map, the 8-direction hero with wall sliding,
  and the camera.
- M4: first fight. The menu battle (turn order, damage, the WILL bar) against the first
  enemy.
- M5: dialogue and choice trees. The talk fight rewritten as fixed options through the
  `sailor_judge` verdict map, and compressed text.
- M6: vertical slice. Title -> first area -> first fight, on mapper 24, in one ROM, playing
  in an emulator. This is the exit: a playable slice, not a tech demo.

Each milestone has one buildable, runnable ROM; no milestone is "documentation only".

## 8. What the proof of concept demonstrates (and does not)

The `poc/` ROM demonstrates: cc65 builds on Linux, the asset packer turns PP title art into
CHR, and a ROM boots to a title screen with a tune, verified headless in Mesen. It does not
demonstrate banking, CHR-RAM streaming, FamiTone2, or the battle and dialogue systems; those
are the later milestones, and the plan above is the route to them, not a claim they are done.

## 9. Headless emulator recipe (proven on Pine, reuse for M2-M6)

Run Mesen2 headless with `--testrunner boot.nes capture.lua` under these three environment
settings: `SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`, and
`DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`. Without the last one, Mesen2's embedded .NET
runtime aborts on a minimal Linux container with `std::bad_cast`; the SDL dummy drivers stop
it from needing a display or audio device. `emu.takeScreenshot()` still captures the PPU
frame, so no X server is needed. `poc/build.sh` carries the working invocation end to end.
