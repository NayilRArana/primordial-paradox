Status: done. Percy stays 16x16, conversion improved to hero parity, face detail honestly reported as impossible at this size. No em or en dashes used.

## What changed per file

1. tools/make_r4_percy.py (new): builds percy_ow_r3 at 128x16, 8 frames, with a per-character palette (navy #004058, blue #0000BC, black, brown #503000, skin #F0D0B0, white #FCFCFC, trident grey #BCBCBC), nearest neighbour pixel grid downscale via make_r3_art.make_frame, per-tile local merging only, nes_check gate before writing. Uses the same sidecar and mirror index code as make_r3_art.run.
2. game/sprites_src/chars/percy_ow_r3.png and .json, game/datafiles/art/percy_ow_r3.png: rewired at 128x16, 5 colours, nes_check ok. Colours present: navy, brown ginger, skin, white shirt, trident grey.
3. game/scripts/pp_overworld/pp_overworld.gml: NOT edited. The Percy draw is generic (pp_art_draw(_sheet, _frame, _sx, _sy, PP_UNTINTED, 1) at pp_overworld.gml:2060) and the macro PP_PERCY_SHEET already names percy_ow_r3 (pp_overworld.gml:2028), so a 16x16 sheet needs no draw change. Hitbox and walk speed are untouched.
4. tests/test_r4_percy.py (new): 6 tests (16x16 8 frames, nes_check, ginger navy trident grey present, GML macro and generic draw, no other character sheet changed size, Percy encounter and map actor still point at Percy).
5. knowledge/round2-2026-12-02/contact-r4-percy.png: Percy source, Percy wired 4x, Zander wired 4x side by side, labelled. Built by knowledge/round2-2026-12-02/make_contact_r4_percy.py.
6. This report.

## Frame size decision (evidence)

The better overworld characters are 16x16: zander_ow_v2 and sailor_ow_v2, named at pp_overworld.gml:1906. tests/test_quay_collision.py::test_every_person_the_overworld_draws_is_as_tall_as_the_sailor pins every person sheet including percy_ow_r3 to 16 px tall, and that test is not in this lane's owned files. Percy therefore stays 16x16, the same size as the better characters. A 24 tall Percy would break that scope pin and make him taller than the hero.

## Exact check

Commands from the repo root:

    .venv/Scripts/python.exe tools/make_r4_percy.py
    .venv/Scripts/python.exe -m pytest tests/test_r4_percy.py tests/test_r3_world.py -q -p no:cacheprovider

Pasted output:

    percy_ow_r3 128x16 colours=5 ok=True
    wired percy_ow_r3, mirror index 219 animations
    14 passed in 1.49s

## Result

14 passed, 0 failed. Honest judgement from contact-r4-percy.png (orchestrator vision): Percy wired is a brown haired man in white and navy walking, holding a grey stick, with head, torso and legs segmented better than Zander's later frames. He is NOT readable as navy torso, ginger beard, or trident at 16x16. The source torso is a white t-shirt with navy jacket edges, so the white torso in game is faithful to the source, not a conversion bug. The trident prongs collapse to a grey fork, the beard merges into the hair, and the face is 1 to 2 skin pixels. Zander_ow_v2 at the same size is also a blue blob with no readable face. So R07 Percy overworld remains PARTIAL: conversion is fixed and at hero parity, but face, beard and trident cannot survive 16 px for any character, hero included. Making Percy 24 tall is the only way to change that, and it needs Nayil to lift the 16 px scope pin in test_quay_collision.py.
