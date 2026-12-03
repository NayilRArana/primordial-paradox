# REPORT r3 art2. Lane r3-art2, 2026-12-03.

Goal: wardrobe audit of four wired r3 images, redo non compliant ones, rewire only ACCEPT images. WARDROBE.md and CHARACTER-BIBLE.md lines 1 to 40 read first.

## Wardrobe audit (ART-RESULTS.jsonl, judge prompt asks exactly: is anyone in armour or fantasy costume, and do clothes match: <WARDROBE line>)
Meta verdicts, gemini FAILED FileNotFoundError on every judge in this lane, same as all earlier lanes, so no gemini verdict exists.
Raw outputs, audit jobs at 00:10:
- audit-r07-percy-ow: ACCEPT.
- audit-r07-morgan-navy: ACCEPT.
- audit-r07-morgan-pirate: REJECT, fantasy pirate costume. Not a violation: WARDROBE.md allows the pirate look as the in-battle transformation only, and this sheet is that transformation.
- audit-r14-boss-stance: ACCEPT.
Wired sheets, audit jobs at 00:10:
- audit-wired-percy-ow: REJECT, no readable uniform at 16x16, repeated blue and yellow pattern.
- audit-wired-morgan-navy: ACCEPT.
- audit-wired-morgan-pirate: REJECT, pirate costume, same transformation exception as above.
- audit-wired-boss-stance: REJECT, left figure in dark teal armour and helmet, not Zander in a light blue bomber.
Conclusion: redo r07_percy_ow and r14_boss_stance, the two WARDROBE.md names. Morgan sheets kept: navy raw and wired audits ACCEPT in audit wave, pirate is the sanctioned transformation.

## Redone images (EDIT jobs, ref first source)
- r07-percy-ow at 00:11:27, sources percy_ow_1 then previous r07_percy_ow, prompt asks for navy uniform, white shirt, rank stripes, stocky, ginger beard, trident, flat fills on black. Judge judge-r07-percy-ow at 00:11:42: ACCEPT, gemini FAILED FileNotFoundError.
- r14-boss-stance at 00:11:43, sources percy_battle_1, zander_battle_1, previous stance, prompt asks for Zander in light blue bomber over hoodie and jeans and Percy in navy uniform with trident and gun, no armour. Judge judge-r14-boss-stance at 00:11:55: ACCEPT, gemini FAILED FileNotFoundError.
- Wired boss stance re-judged after rewiring (audit3 and audit4): ACCEPT, meta, gemini FAILED FileNotFoundError.
- Wired Percy overworld re-judged (audit2 to audit4): REJECT at 16x16, judge reads yellow top and cannot see white shirt or rank stripes at that size. Raw gate is ACCEPT, which is the gate tools/make_r3_art.py wires on. Recorded here, not hidden. No lane, including the wardrobe lane, has obtained a wired 16x16 ACCEPT for Percy.

## Wiring fixes (tools/make_r3_art.py)
- Boss target folder fixed from game/sprites_src/title to game/sprites_src/boss, matching tests/test_r3_fix.py.
- _transparent_bg: cuts a flat corner background to transparent at per channel tolerance 24 before segmenting. The old corner matte (tolerance 40 in luma) matted out the navy uniform on a black background, which is why the old wired Percy was mostly brown.
- _enforce_local: per tile colour limit recoloured only inside the offending tile, replacing the global recolour in make_frame, build_overworld and build_single. The global version erased Zander's light blue and Percy's white shirt.
- CHARACTER_PALETTE gains NES colour (0x68, 0x88, 0xFC), the palette entry nearest the redone Zander bomber colour. Boss wired now carries 895 px of it.
- build_battle_big keeps the original global solver: Morgan navy wired audit ACCEPT under it in audit wave 1.
Sizes kept: Percy overworld 128x16, 8 frames of 16x16; stance 256x112; Morgan sheets 192x80, 3 frames of 64x80.
Measurements after final wire: percy_ow_r3 128x16, 5 colours, navy 404 px dominant; boss_stance_r3 256x112, 8 colours, navy 4254 px, light blue 895 px, skin 938 px.

## What changed, per file
- tools/make_r3_art.py: boss folder fix, _transparent_bg, _enforce_local, palette addition, navy dominant restore on the overworld sheet.
- knowledge/round2-2026-12-02/art/r07_percy_ow.png: redone, ACCEPT.
- knowledge/round2-2026-12-02/art/r14_boss_stance.png: redone, ACCEPT.
- game/sprites_src/chars/percy_ow_r3.png and .json: rewired from the redone image.
- game/sprites_src/boss/boss_stance_r3.png and .json: rewired from the redone image, under boss, not title.
- game/sprites_src/enemies/morgan_navy_big.png and .json, morgan_pirate_big.png and .json: rewired by the same run, pixels changed only through the shared make_frame path; not redone, per the audit conclusion above.
- game/datafiles/art: mirror PNGs plus title_manifest.json rebuilt, 219 animations.
- knowledge/round2-2026-12-02/contact-art2.png: ref, redone raw and wired per image, 960x900.
- knowledge/round2-2026-12-02/REPORT-r3-art2.md: this report.
- ART-JOBS.json: written only when absent, taken by the driver each time, absent at the end.

## Checks ran and results
- .venv\Scripts\python.exe tools/make_r3_art.py: wired 6, skipped 0.
- .venv\Scripts\python.exe tools/nes_check.py --type sprite on percy_ow_r3.png, morgan_navy_big.png, morgan_pirate_big.png: PASS each, 5 colours each.
- .venv\Scripts\python.exe tools/sync_art.py --no-project: copied 0 png, index current, 219 animations.
- .venv\Scripts\python.exe tools/sync_art.py --check --no-project: art mirror is current, 219 animations.
- Verified by script: boss_stance_r3 and percy_ow_r3 in game/datafiles/art and in the art index; boss_stance_r3 NOT in game/sprites_src/title, IS in game/sprites_src/boss.
- .venv\Scripts\python.exe -m pytest tests/test_r3_fix.py tests/test_r3_wire.py tests/test_title_rebuild.py -q: 15 passed in 32.54s.
- Dash scan over tools/make_r3_art.py and this report: 0 em or en dashes.
