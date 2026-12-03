# Lane r4-percy brief. Repo is the cwd. Work only there. No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r4-percy.md. Write it early.

Coordinator verdict: Percy overworld in game is unreadable blobs at 16x16. Faces and beard are mud. The old blocker said the trident is subpixel at 16x16. Round 4 order: for Percy overworld use the same frame size the better overworld characters use, or a larger one with the code changes needed.

You own ONLY these paths:
- tools\make_r3_art.py is NOT yours (another lane owns it). You may add a NEW tool file tools\make_r4_percy.py (new) that builds the Percy overworld sheet using tools\sprite_pipe.py read-only style (import it, do not edit it).
- game\sprites_src\chars\percy_ow_r3.png, game\sprites_src\chars\percy_ow_r3.json
- game\datafiles\art\percy_ow_r3.png
- game\scripts\pp_overworld\pp_overworld.gml (only the Percy sheet macro and the Percy draw size/position code, read it first and change the minimum)
- tests\test_r4_percy.py (new)
- knowledge\round2-2026-12-02\REPORT-r4-percy.md
You do NOT own any other GML, data, or the Morgan and boss files.

Source: knowledge\round2-2026-12-02\art\r07_percy_ow.png (raw, judge ACCEPT). Style refs: knowledge\round2-2026-12-02\art\refs\percy_ow_1.png and percy_battle_1.png, wardrobe in knowledge\round2-2026-12-02\WARDROBE.md (Percy: modern Royal Navy lieutenant uniform, navy, rank stripes, white shirt, stocky, ginger brown beard, trident visible), plus knowledge\CHARACTER-BIBLE.md lines 1 to 40.

Tasks:
1. Read pp_overworld.gml for how PP_PERCY_SHEET and the Percy actor are drawn, and read the sidecars of the better overworld characters in game\sprites_src\chars (which frame size do they use, 16x16 or 24x24 or other). Pick the same frame size as the better characters, or 24x24 if all are 16x16 and 16x16 is unreadable. A 24x24 Percy sheet is 192x24 for 8 frames. Build it with tools\make_r4_percy.py: per-character palette from the source colours (navy, white shirt, ginger beard, skin, trident steel), nearest neighbour pixel grid downscale only (source is pixel art, detect its grid), per-tile local colour merging only, nes_check legal. Keep the trident visible and the beard ginger, not yellow and not mud.
2. Change pp_overworld.gml the minimum needed so Percy draws at the new frame size (macro value, any draw scale or offset that assumes 16x16). Keep hitbox, collision and walk speed unchanged. If the draw code is generic over frame size, say so and change only the macro.
3. test_r4_percy.py: assert Percy sheet is the new size, nes_check legal, has a ginger beard colour and a navy colour and a trident steel colour present (name the exact NES rgb values), the GML macro names percy_ow_r3, and no other character sheet changed size. Also assert Percy dialogue and encounter data still point at Percy (read data, do not edit it).
4. Add Percy source vs in-game 4x to knowledge\round2-2026-12-02\contact-r4-percy.png with text labels (source left, wired 4x right, nearest neighbour).

Acceptance: .venv\Scripts\python.exe -m pytest tests/test_r4_percy.py tests/test_r3_world.py -q -p no:cacheprovider passes; contact-r4-percy.png exists. Paste output. End report with: what changed per file, exact check, result, the frame size chosen and why, and a plain list of anything still not recognisable when you look at contact-r4-percy.png yourself.