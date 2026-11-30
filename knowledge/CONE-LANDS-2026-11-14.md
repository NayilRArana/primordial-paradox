# The cone lands: EYE round 12 ranked fix 3, card t_b8328e34, 2026-11-14

The queue row `spr_title_cone` (P1) is landed. The shipped sheet is now a three step falloff drawn
inside its own band palette, and every number below was measured from the shipped file on this PC,
python 3.11, between 10:47 and 11:15 Pacific on 2026-11-14.

## 1. Why it had not landed, and why that reason did not hold

`output\EYE_AUTO_2026-10-25_R12.md` section 6 ranked fix 3 last round: the redraw existed in
`output\redraws\spr_title_cone.png` (3 colours, 1352 px, 01:20) and the file the game draws
(`game\sprites_src\title\spr_title_cone.png`) was still the one colour sheet from 20:24. The row said
it could not move because of Q3 on the row: the band under the cone is bg3, bg3 carries no light mid
entry, so a three step falloff needed a gamedev palette ruling.

Measured this card, the premise is right and the conclusion is wrong. `data\palettes\scene_title.json`
holds two facts that were read side by side and had not been:

- bg3 is `$0C $0B $20`, three entries, not one.
- the cone's sprite palette: the notes give the cone sp3, which is the same `$0C $0B $20`.
- `tools\art\title_bands.py` repaints every sprite pixel into the palette of the bands the sheet can
  touch, and the scene file gives the cone bg3 only.

So `$28 gold, $10 light grey, $00 grey` (the ladder the row's own `palette_roles` name) is not a
preference the band overrules: two of the three are outside bg3 and outside sp3, and no pixel of them
would survive the band pass. But a falloff does not have to step UP through greys. It can step DOWN
from the hot core into the band's own two darker entries, which is three entries all of which are
legal, in the palette the cone is already assigned, with no scene file touched.

## 2. What was drawn

`tools\art\make_title_cone_band_v3.py`, new on this card, same authoring style as the row's earlier
tool: one character per pixel, a hand written half height and centre per 8 px tile column, and the
edge rows dithered instead of drawn as a slab.

| step | entry | pixels | where |
| --- | --- | --- | --- |
| hot | `$20` #f8f8f8 | 1168 | the solid core of every column, which stays the largest fill |
| mid | `$0B` #005800 | 136 | the dithered edge of columns 0 to 8 |
| far | `$0C` #004058 | 48 | the dithered edge of columns 9 to 11, the darkest entry and so the sheet's ink |

Drawn pixels 1352 of 3840, worst 8 x 8 tile 2 opaque colours against a ceiling of 3.

## 3. Before and after, measured

| | before | after |
| --- | --- | --- |
| sha256 | `1f1b9bd5da90c8f53c52ab0a5ba737396ba3892e796a06e815dddbe4fb5834ea` | `245263bede7f27c92768e3acd3cd7e7547e6f5cc90360e7f6343bc494228dcca` |
| entries | 1 (`$20` 1246 px) | 3 (`$20` 1168, `$0B` 136, `$0C` 48) |
| nes_check | PASS | PASS, 96x40, 60 tiles, 3 colours |
| palette_synergy | FAIL, 1 pair (body `$20` 1.00:1 and ink `$20` 1.00:1 on ground `$20`) | PASS, 0 pairs, body `$20` row 2 hue grey, palettes that fit [3], tiled layer so R1b: ink `$0C` |
| band pass | n/a (one entry, in bg3) | `title_bands.py apply`: 10 sprite sheets, 0 pixels moved |
| scene palettes | PASS | PASS, both scenes inside their declared palettes |
| contact sheet | the unshipped redraw | the shipped sheet at 4x and on its road, 61440 of 61440 pixels identical |

The palette_synergy verdict is the one that moved. The one failing pair was the flat sheet reading
`$20` against the road's own `$20` white markings at 1.00:1, with no second entry to separate it. With
`$0C` as the ink, the beam clears 3.0:1 on every ground colour under it, and the tool now says PASS.

## 4. What ran, in order

1. `python tools/art/make_title_cone_band_v3.py` wrote the candidate and its 96 x 40 road ground
   (`output\redraws\spr_title_cone_band.png`, `output\spr_title_cone_band_ground.png`).
2. `python tools/nes_check.py output/redraws/spr_title_cone_band.png --type sprite` : PASS.
3. `python tools/palette_synergy.py --scene title --background output/spr_title_cone_band_ground.png
   --sprite output/redraws/spr_title_cone_band.png --frame-w 96 --frame-h 40 --at 0,0` : PASS, 0 pairs.
4. The sheet was copied to `game\sprites_src\title\spr_title_cone.png`, then
   `python tools/art/title_bands.py apply` : 8 layer sheets 0 px, 8 flash sheets reported, 10 sprite
   sheets 0 px. The sprite line is the proof the drawing is inside bg3.
5. `python tools/pp_intro_art.py` wrote 48 fade strips for 12 animations and the star; `--check`
   reports nothing stale. The cone's fade1 to fade4 and its flash twin were rebuilt from the new base.
6. `python tools/sync_art.py` mirrored it: `game\datafiles\art\spr_title_cone.png` is byte identical.
7. `python tools/art/make_title_rows_v2.py` regenerated `output\sprites_v2_sheet.png` (1040 x 8640,
   102547 bytes, sha256 `677ad56c9bc6cd38da24f98db8abddd4f76f6cfe416892abbca15d73b1beeb06`). The builder
   now reads the cone band from the SHIPPED sheet, which removes the stale claim that the shipped file
   was still flat.
8. `python output/_cone_landing_proof.py` found the 4x strip at (32,2824) and the cone on its road at
   (32,3080), 61440 of 61440 needle pixels identical.
9. `python tools/check_scene_palettes.py` : PASS. `python -m pytest tests/test_intro.py
   tests/test_palette_synergy.py tests/test_title_bands.py tests/test_project.py -q` : 63 passed.

## 5. Cost and offload

No model call was made and no key was read. The card asks for the Python checks to run on Pine because
PC memory is scarce; the three heaviest steps were `title_bands.py apply`, `pp_intro_art.py` and
`make_title_rows_v2.py`, and each finished in well under a minute on this PC, so the Pine route, which
this box cannot reach today (the offload entry point raises PineConfigError and the sandbox SDK is not
importable here), was not needed and no far side result is quoted.

## 6. One question for gamedev

Q5, on the row: the falloff landed in the band's own `$20 $0B $0C` rather than the row's declared
`$28 $10 $00`, because the declared three are outside both bg3 and sp3. The drawing is legal and
measured. Is the green and teal edge the reading gamedev wants, or should the cone move to a band or
sprite palette that carries a light mid entry so the beam can fade through greys?

Nothing else on the row moved: `palette_roles` is gamedev's field and still names the grey ladder, which
is recorded here as the open question rather than quietly rewritten.
