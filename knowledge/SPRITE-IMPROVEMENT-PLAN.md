# Sprite Improvement Plan: FF Study + Meta Model Pipeline

Status: ACTIVE (2026-11-28)
Goal: Replace blocky v3 procedural sprites with FF-quality pixel art using muse-image as reference

## Why v4 (muse-image downscale) failed

muse-image generates 1024px+ concept paintings. Downscaling 16:1 to 64x80 destroys all recognizable features.
The sprites became abstract color swirls. Proven failure, do not repeat.

## The correct approach

1. Study how FF1-6 achieve recognizable sprites at NES resolution
2. Use muse-image ONLY for concept reference (high res, never downscaled into the game)
3. Build pixel grids procedurally at native 64x80 (enemies) or 24x32 (party), informed by the study
4. Apply NES palette constraints from the first pixel, not as a post-process

## Phase 1: FF Sprite Deep Study (3 workers, parallel)

### Worker A: FF1-3 Enemy Sprites
- Find FF1, FF2, FF3 enemy sprite sheets online (spriters-resource.com, etc.)
- For each game, document:
  - Sprite canvas sizes (small, medium, large enemies)
  - Color count per sprite and per 8x8 tile
  - How humanoid enemies handle anatomy at low resolution (head:body ratio, limb width)
  - How monsters handle organic shapes (curves via dithering, implied detail)
  - Background contrast techniques (outline color choices)
- Output: knowledge/study/ff_enemy_study_1_3.md

### Worker B: FF4-6 Enemy Sprites
- Same analysis for FF4, FF5, FF6
- Special focus on FF6 which has the richest enemy sprites on SNES
  - Note: FF4-6 are SNES (more colors) but anatomy/proportion lessons still apply
- Document the jump in quality from NES to SNES and what techniques carry back
- Output: knowledge/study/ff_enemy_study_4_6.md

### Worker C: FF1-6 Player/Party Sprites + Battle Poses
- Analyze the party member battle sprites across all 6 games
- Focus on: how warriors/knights/mages are distinguished at 16x24 to 32x48
- Document: stance, weapon placement, cape/robe handling, color role assignment
- Special attention to FF1 (NES, closest to our constraints)
- Output: knowledge/study/ff_party_study.md

## Phase 2: Muse-image Concept Generation (4 workers, after Phase 1)

Using study findings to craft better prompts. Each worker generates concepts for 2-3 enemies.

Workers D-G each get:
- The FF study documents as input
- 2-3 enemies to generate concepts for
- Prompt template incorporating study findings
- Output: concept PNGs at 512x512 or larger, saved to scratchpad per enemy

Enemy assignments:
- Worker D: morgan_big, percy_big (the bosses, most important)
- Worker E: navy_sailor, navy_sailor_big, petty_officer
- Worker F: bilge_slime, deck_rat, gull
- Worker G: rogue_wave, rope_knot

## Phase 3: Procedural Sprite Construction (4 workers, after Phase 2)

Each worker gets:
- The concept images from Phase 2 as visual reference
- The FF study rules
- The NES palette (data/nes_palette.json: 55 usable colors)
- The sprite format spec (64x80 x 3 frames, 5 colors max per frame, 3+transparent per 8x8 tile)
- Assignment: build a Python script that outputs compliant PNG strips

Same worker assignments as Phase 2.

## Phase 4: Portrait Fix (1 worker, parallel with Phase 1)

### Worker H: NES-style Portraits
- Current Morgan and Uriel portraits are photorealistic, wrong style
- Generate NES pixel art style 48x48 portraits for both
- Use muse-image for reference, then hand-pixel at 48x48
- Match the style of the existing percy/konrad/zander portraits
- Output: portrait PNGs in sprites_src/chars/

## Phase 5: Review and Install (manager)

- Review each worker output against NES compliance
- Run check_data.py and per-frame checks
- Install to game directories
- Rebuild Windows exe
- Test in game

## Constraints

- NES palette: data/nes_palette.json (55 colors)
- Enemy format: 64x80 per frame, 3 frames (idle0, idle1=1px bob, hit=NES brightness remap), strip = 192x80
- Party format: 24x32 per frame, 7 frames (bob offsets [0,0,-1,-1,0,0,1]), strip = 168x32
- Per frame: max 5 opaque colors
- Per 8x8 tile: max 3 opaque colors + transparent
- Hit frame: each color maps to a brighter NES color via NES_BRIGHT_MAP
- Anchor: bottom_centre for enemies

## Files

- NES palette: D:\AI Agent Automations\Shared\projects\primordial-paradox\data\nes_palette.json
- Enemy sprite dir: game\datafiles\art\ and game\sprites_src\chars\
- Party sprite script: scratchpad\make_cv_sprites_v9.py
- v3 enemy sprite script: (procedural, in earlier session)
- Art manifest: game\datafiles\art\title_manifest.json
- Compliance checker: tools\check_data.py
