# Lane r5-percy brief. Repo is the cwd: D:\AI Agent Automations\Shared\projects\primordial-paradox. Work only there. No em or en dashes anywhere (check your files for chr(0x2013) and chr(0x2014)). Never reset, checkout, stash or clean git. No credentials, no commits. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r5-percy.md. Write it early.

Goal: close R07 Percy overworld. Round 4 left Percy at 16x16 where face, beard and trident prongs cannot survive. BRIEF Round 4 says: "For Percy overworld use the same frame size the better overworld characters use, or a larger one with the code changes needed." This lane is authorised to do the larger one and to update the 16 px pin.

Context to read first: knowledge\round2-2026-12-02\REPORT-r4-percy.md, tools\make_r4_percy.py, tools\make_r3_art.py (TARGETS, sidecar, make_frame, check_image, _enforce_local, _dominant, _recolour), tests\test_r4_percy.py, tests\test_quay_collision.py::test_every_person_the_overworld_draws_is_as_tall_as_the_sailor, game\scripts\pp_overworld\pp_overworld.gml lines 1900 to 2075 (hero draw, PP_HERO8_DY, actor sheet, actor draw), knowledge\round2-2026-12-02\WARDROBE.md.

You own ONLY these paths:
- tools\make_r5_percy.py (new; a copy of make_r4_percy.py adapted, do not edit make_r4_percy.py)
- game\sprites_src\chars\percy_ow_r3.png and percy_ow_r3.json
- game\datafiles\art\percy_ow_r3.png
- game\scripts\pp_overworld\pp_overworld.gml (only if a draw offset for Percy is needed; keep the edit minimal and say so in the report)
- tests\test_r4_percy.py
- tests\test_quay_collision.py (only the height pin test; document the Percy exception in the test docstring and comments)
- knowledge\round2-2026-12-02\REPORT-r5-percy.md
- knowledge\round2-2026-12-02\contact-r5-percy.png
- knowledge\round2-2026-12-02\make_contact_r5_percy.py (new)

Tasks:
1. Rebuild percy_ow_r3 at 16 wide x 24 tall, 8 frames (sheet 128x24), from the existing accepted source knowledge\round2-2026-12-02\art\r07_percy_ow.png (read it first, note its real pixel size and grid; use nearest neighbour pixel grid downscale only, the same per-character palette and local merging as make_r4_percy.py). Keep the figure bottom anchored in the 24 tall frame so his feet line up with the 16 tall people when drawn. Wardrobe: modern Royal Navy lieutenant uniform, navy, white shirt, ginger brown beard, trident visible. At 24 tall a face (skin plus eye pixels), a separate beard mass and a visible trident fork must survive. Do not add new colours outside the NES palette; nes_check must pass. Write percy_ow_r3.json sidecar with frame_h 24 and the same fps and frames as before. Wire the datafiles mirror and the art index the way make_r4_percy.py does.
2. Check how pp_art_draw and pp_world_sheet_frame use frame_h for the actor draw at pp_overworld.gml:2060. If a 24 tall frame draws 8 px too high or too low relative to the feet box, add the smallest GML offset for the Percy actor only (for example a named macro next to PP_PERCY_SHEET) and explain it. If no offset is needed, prove it by reading the draw code and say so. Do not change the hero, sailor, ped or any other sheet or draw.
3. Update tests\test_quay_collision.py height pin: hero, sailor and the other person sheets stay 16, Percy is 24 by exception, with the reason in the docstring (R07, face and beard cannot survive 16 px, BRIEF Round 4 authorisation). Do not weaken any other assertion in that file. Update tests\test_r4_percy.py for 24 tall (16x24 frames, 128x24 sheet, ginger, navy, white, trident grey present, face pixels present: skin pixels in the top third of the frame, a beard coloured mass below the face, frame_h 24 in the sidecar, no other sheet changed size).
4. Build knowledge\round2-2026-12-02\contact-r5-percy.png: source beside the wired Percy frame scaled 4x (nearest neighbour) beside Zander wired 4x, labelled. Judge it yourself with vision: is Percy's hair, face, beard, navy uniform and trident clearly recognisable at 4x, and does he read as a person at 1x? Report the verdict plainly. If the face or beard still fails, say so plainly and stop; do not claim success.
5. Run: .venv\Scripts\python.exe tools\make_r5_percy.py, then .venv\Scripts\python.exe -m pytest tests/test_r4_percy.py tests/test_quay_collision.py tests/test_r3_wire.py -q -p no:cacheprovider. Paste full output in the report.

Acceptance: REPORT-r5-percy.md exists, percy_ow_r3 is 128x24 with sidecar frame_h 24, nes_check passes, the three test files pass, contact-r5-percy.png exists with an honest vision verdict, and the report ends with: what changed per file, exact check, result.
