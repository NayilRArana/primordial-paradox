# REPORT r3 art3. Lane r3-art3, 2026-12-03.

Verdict up front: Morgan navy wired ACCEPT. Percy wired 16x16 not ACCEPT after two honest attempts; the failure is named below with verdicts pasted, not faked.

## Starting point
WARDROBE.md, REPORT-r3-art2.md and ART-RESULTS.jsonl orch rows read first. Orch verdicts on the sheets as found:
- orch-morgan-navy-wired: REJECT, stylized fantasy captain costume with oversized caps, not modern navy uniform.
- orch-percy-ow-wired: REJECT, yellow top and blue trousers, no navy uniform, white shirt, rank stripes, ginger beard or trident.
- orch-boss-stance-wired: ACCEPT. orch-morgan-pirate-wired: pirate, sanctioned in-battle transformation, left alone.

## Measurement (script files in D:\Temp\pp-tmp: measure_art3.py, trace_art3.py, proto_percy.py, proto_morgan.py, verify_fix.py, measure_new.py)
Wired Percy as found, 128x16: navy #004058 404 px, yellow #f8b800 236, light grey #bcbcbc 104, skin 68, brown 64. Zero white pixels. Raw r07_percy_ow as found: navy about 383k px, orange #fe6b00 about 100k px (ginger beard and hair mass), near white about 69k px. Trace through make_frame at 16x16: fit_frame leaves 111 opaque px per frame; quantise snaps shirt blends to light grey, the only palette entry near them, and the orange mass to yellow, the only entry near orange; _enforce_local then grows yellow 22 to 28 px per frame. So the yellow top was the beard and the white shirt died at the snap step. Wiring alone cannot restore white from that raw: with yellow and grey removed from the palette the sheet collapses to 3 colours, navy 364, skin 280, brown 232, white and black gone. Raw was the problem for Percy at 16x16.
Wired Morgan navy as found, 192x80: frame 0 has 5 colours with white 191 px, frame 1 has only 3 colours with brown dominant 1001 and white swollen to 574, frame 2 has only 3 colours and no white. Cause: build_battle_big ran sprite_pipe.enforce_tile_colours, the global solver that recolours the victim colour across the whole frame on every merge, three times. The art2 rewire changed Morgan pixels through the shared make_frame path and left that solver in build_battle_big, so the audited sheet became three different outfits.

## Wiring fixes (tools/make_r3_art.py)
- build_battle_big: global enforce_tile_colours replaced with _enforce_local on step, hit and sheet, plus a dominant restore on the sheet. After fix every frame is navy about 918, white 191 to 193, nes_check PASS. Pirate sheet got the same consistent frames through the same path; its design was not redone.
- New OVERWORLD_PALETTE (navy, blue, black, brown, skin, white; no yellow, no light grey), used only for the overworld kind in run(). Only Percy uses that builder. Orange now snaps to brown, shirt light pixels snap to white.
Sizes kept: Percy 128x16, 8 frames of 16x16. Morgan 192x80, 3 frames of 64x80.

## Redone raw images (EDIT jobs through ART-JOBS.json, written only when absent, checked by script each time; driver ran them, ART-JOBS.json absent at end)
Morgan: no Morgan ref file exists, so the edit used the previous r07_morgan_navy output as sole source, as the brief directs. Prompt asked normal white peaked cap, no eye patch, no big beard, no tricorn, no pirate costume, navy double breasted coat, white shirt, clipboard. Raw judge judge-r07-morgan-navy: ACCEPT, single figure in matching modern navy captain uniform with cap, epaulettes and sleeve stripes.
Percy attempt 1: edit with ref percy_ow_1 first source then previous r07_percy_ow, prompt asked large flat white shirt front, navy jacket open, small brown beard, no orange mass. Raw judge ACCEPT, navy uniform with white shirt, rank stripes, stocky, ginger beard, trident. Wired 128x16 then had navy 428, white 84 (12 per frame), zero yellow, zero grey. nes_check PASS.
Percy attempt 2: edit again, same sources, prompt asked thick white rank stripe bands and a thick wide three pronged trident upright beside the body. Raw judge ACCEPT, navy uniform with white shirt and sleeve rank stripes, stocky ginger bearded figure holding a trident. Wired 128x16 then had navy 432, white 60, skin 340, brown 68. nes_check PASS.

## Wired judge verdicts (exact WARDROBE question, on game/datafiles/art sheets after sync)
Attempt 1, ids art3-percy-ow-wired and art3-morgan-navy-wired:
- art3-percy-ow-wired: REJECT, No trident is visible and the navy uniform lacks clear rank stripes/white shirt detail.
- art3-morgan-navy-wired: REJECT, The figures wear fantasy pirate-captain outfits with eye patches/beards, not a modern navy uniform, and their colours/details do not match across all three.
Attempt 2, ids art3b-percy-ow-wired and art3b-morgan-navy-wired:
- art3b-percy-ow-wired: REJECT, No trident is visible on Percy in the image.
- art3b-morgan-navy-wired: ACCEPT, All three match in a modern navy captain uniform, with no armour or fantasy costume.
Gemini returned FAILED FileNotFoundError on every judge in this lane, same as all earlier lanes, so no gemini verdict exists. Meta is the judge of record.
Percy conclusion, honest: the trident is a thin prop and at 16x16 full body scale it is sub pixel and does not survive fit and quantise, even in a raw the raw judge ACCEPTs with a trident in hand. White now survives (60 px) and yellow is gone, so the wardrobe failure narrowed to the trident, but the wired sheet still does not pass. Two honest attempts used. I did not draw a trident by hand or claim an ACCEPT that does not exist.

## What changed, per file
- tools/make_r3_art.py: build_battle_big local solver plus dominant restore; new OVERWORLD_PALETTE used for overworld kind only.
- knowledge/round2-2026-12-02/art/r07_percy_ow.png: redone twice via edit jobs, final raw judge ACCEPT.
- knowledge/round2-2026-12-02/art/r07_morgan_navy.png: redone once via edit job from previous output as sole source, raw judge ACCEPT.
- game/sprites_src/chars/percy_ow_r3.png and .json: rewired from final raw, 128x16, 4 colours, navy 432, white 60, no yellow.
- game/sprites_src/enemies/morgan_navy_big.png and .json: rewired from redone raw, 192x80, 5 colours, navy 2367, white 493, frames consistent.
- game/sprites_src/enemies/morgan_pirate_big.png and .json: rewired by the same run through the fixed battle_big path only, design unchanged.
- game/datafiles/art: mirror PNGs copied by make_r3_art and sync_art, title_manifest.json rebuilt, 219 animations.
- knowledge/round2-2026-12-02/contact-art3.png: before and after wired sheets plus final raws and ref, 1280x590.
- knowledge/round2-2026-12-02/REPORT-r3-art3.md: this report.
- ART-JOBS.json: written only when absent (script checked absent before each batch), taken by the driver each time, absent at end.

## Checks ran and results
- .venv\Scripts\python.exe tools/make_r3_art.py: wired 6, skipped 0.
- .venv\Scripts\python.exe tools/nes_check.py --type sprite on percy_ow_r3.png, morgan_navy_big.png, morgan_pirate_big.png: PASS each.
- .venv\Scripts\python.exe tools/sync_art.py --no-project: copied 0 png, index current, 219 animations.
- .venv\Scripts\python.exe tools/sync_art.py --check --no-project: art mirror is current, 219 animations.
- Verified by script: percy_ow_r3 and morgan_navy_big in game/datafiles/art and in the art index; boss_stance_r3 still in game/sprites_src/boss; Percy sheet 128x16, Morgan sheet 192x80.
- .venv\Scripts\python.exe -m pytest tests/test_r3_fix.py tests/test_r3_wire.py -q: 12 passed.
- Dash scan over tools/make_r3_art.py and this report: 0 em or en dashes.
- Judge acceptance: Morgan navy wired ACCEPT (art3b-morgan-navy-wired). Percy wired REJECT twice (art3-percy-ow-wired, art3b-percy-ow-wired), stated above with verdicts pasted.
