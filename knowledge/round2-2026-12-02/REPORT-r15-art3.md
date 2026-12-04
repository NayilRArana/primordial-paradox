# R15 Percy battle sprite, art lane 3: report

Date: 2026-12-04. Lane: r15-art3. Sheet: game/sprites_src/chars/percy_battle.png.

## Verdict up front

PARTIAL. Two honest conversion attempts were run against the
wired judge. Both were REJECTED by Meta at wired sheet level,
quoted in full below. The best sheet (attempt 2, hash
f07830fb...) is kept and wired, synced and tested, but it is
NOT judge accepted. The strip level ACCEPT for strip C stands;
the loss happens in the shrink to 24x32, and the remaining gap
is mostly pose 1 to 3, where the pistol lies across the torso
or is raised, plus a beard that at 24 px cannot be made to read
as separate from hair by conversion alone.

## Judge verdicts, quoted verbatim

Attempt 1 (emphasis: shaft completion, pistol steel outline,
beard growth; judge composite diag_r15_art3_judgecomp.png):

  judge-r15-art3-percy-battle-wired, meta (2026-12-04 14:22:37):
  "REJECT

  1. **Trident in every pose?** No. **2. Black flintlock pistol
  in every pose?** No. **3. Ginger beard in every pose?** No.
  **4. Armour/fantasy costume?** No - all poses are in the navy
  Royal Navy uniform, not armour, but the required
  weapons/beard are not consistently readable.

  Per-pose, left to right 1-7:

  1. A tall grey pronged object is beside him, possibly a
  trident shaft, but no pistol is visible in his hands, and his
  face shows orange hair with no clearly readable beard at 4x.
  2. No trident is visible; he holds a long brown
  rifle/musket-like object, not a clearly black flintlock
  pistol, and his face is a blur of orange with no clear beard.
  3. A trident is raised overhead on the left, but no pistol
  is visible, and the beard merges into orange hair/face with
  no clear separation.
  4. A trident is raised in the left hand and a small black
  pistol is pointed right in the right hand - the closest to
  complete - but the beard is still not clearly distinct from
  skin/hair at this size.
  5. No clear trident is visible; a black pistol is pointed
  right, but the beard is not clearly visible - the face is
  mostly light skin under orange hair.
  6. A trident shaft/prongs are raised at the top, but the
  weapon in his hands reads as a brown rifle, not a clearly
  black flintlock pistol, and no clear beard is readable.
  7. A trident is faintly visible behind/above him and a black
  pistol is pointed right, but the beard is not clearly
  visible - the face is a small light/orange pixel block."

  judge-r15-art3-percy-battle-wired, gemini (2026-12-04
  14:22:37): "**REJECT** ... 1. **Steel trident:** No. The
  trident prongs are completely missing in Pose 2 and Pose 3,
  where only a plain white shaft is shown. 2. **Black
  flintlock pistol:** No. The sidearm is unclear or missing
  across multiple poses; it appears as an indistinct brown bar
  in Pose 2, an ambiguous raised shape in Pose 3, a solid
  dark-blue block in Pose 5, and resembles a brown
  rifle/long gun rather than a black flintlock pistol in Poses
  1, 4, 6, and 7. 3. **Ginger beard:** Yes, the prominent
  ginger beard is clearly depicted on his face in all 7 poses.
  4. **Armour/fantasy costume:** No, the character wears a
  standard naval uniform in all frames without armour or
  fantasy elements."

Attempt 2 (added: prong lengthening, shaft over navy, brown
barrel runs projecting past the body recoloured black, beard
grown twice):

  judge-r15-art3b-percy-battle-wired, meta (2026-12-04
  14:25:16): "REJECT

  **Pose 1 (far left):** A white trident shaft is visible
  vertically at right, but no black flintlock pistol can be
  seen. The head is pixelated orange/white with no clearly
  readable ginger beard on a face, and the figure appears to
  be in side/back view.

  **Pose 2:** A light trident shaft is faintly visible behind
  the body and a brownish object may be held, but a black
  pistol is not clearly readable at this size. Orange
  hair/beard pixelation is present, but the beard outline on
  the face is indistinct.

  **Pose 3:** The trident is visible as a vertical central
  shaft, but no clearly black flintlock pistol is discernible.
  Orange facial hair is suggested by pixel blocks, though not
  clearly delineated as a beard.

  **Pose 4:** The trident is visible behind the figure and a
  black pistol is clearly extended to the right, but the face
  is in profile with the orange hair/beard merging into one
  small blob, so a ginger beard is not clearly visible. This
  is the clearest pistol pose, but it does not meet all
  criteria.

  **Pose 5:** The trident is visible centrally and a small
  dark pistol shape is extended to the right, though only
  marginally clear. Orange hair/beard pixels are present, but
  the beard itself is not clearly separate from the hair at
  this size.

  **Pose 6:** The trident is clearly visible at right, but no
  pistol is visible in either hand. Orange head pixels are
  present, but no clear beard on a visible face.

  **Pose 7 (far right):** The trident is clearly visible at
  right and ..." (truncated at 1500 chars by art_run.py)

  judge-r15-art3b-percy-battle-wired, gemini: "FAILED
  TimeoutError" (logged, moved on per brief).

Environment note: one direct run of art_run.py from this lane's
shell returned meta "FAILED MetaKeyMissing" and gemini "FAILED
NotConfigured" (2026-12-04 14:22:36). No key was read or
sought in any file. The lane driver (spawn.py art thread)
consumed ART-JOBS.json and ran the same job with its own
environment, producing the verdicts above. ART-JOBS.json was
written only while absent, one writer at a time, and never
edited while the driver ran it.

## What changed

tools/make_percy_battle_r15.py now converts strip C with lane 3
emphasis (all printed per frame, palette legal, 1 px side
margin respected, final local per tile solver restores NES
tile legality):

  Attempt 1: shaft completion (prong centre column filled into
  transparent below the prongs), steel outline around black
  components touching steel (flintlock beside its steel lock),
  beard growth (ginger touching skin grows 1 px down into
  transparent or navy). A strip level steel dilation was tried
  and removed: it merged the diagonal prongs into a grey blob
  (vision confirmed), and 1 px frame dilation did the same
  through diagonal gaps, so no dilation ships. The dominant
  colour restore was guarded to navy only, because under
  thickening it recoloured a whole steel frame to brown.

  Attempt 2: prong lengthening (top steel grows 2 px up),
  shaft completion also over navy (continuous shaft over the
  torso), pistol blackening (horizontal brown runs of 4+ whose
  barrel end projects past the body recoloured black; coat and
  belt browns untouched), beard growth twice.

Measured on the final sheet (diag_r15_art3_contact.py): steel
per frame 76, 17, 43, 48, 42, 51, 52 (art lane 2 was 38, 3, 21,
27, 25, 23, 34); black per frame 20, 34, 15, 11, 51, 16, 30;
ginger per frame 28, 24, 13, 30, 33, 27, 33; navy per frame
104, 71, 77, 92, 80, 98, 118; longest vertical steel run per
frame 16, 8, 8, 16, 8, 16, 16 (art lane 2 pose 2 had 3 steel
pixels total and no shaft run).

Files written: game/sprites_src/chars/percy_battle.png
(168x32, 8 colours), game/datafiles/art/percy_battle.png via
tools/sync_art.py --no-project, tools/make_percy_battle_r15.py
(lane 3 emphasis), tests/test_r15_percy_battle.py (new hash
pin, steel run and beard position checks, art lane 2 and
recolour hashes asserted different),
knowledge/round2-2026-12-02/contact-r15-percy.png (old sheet
beside final sheet at 4x, Zander below, 1344x271),
knowledge/round2-2026-12-02/diag_r15_art3_judgecomp.png
(672x416), diag_r15_art3_*.py diagnostics, ART-JOBS.json (two
judge jobs, consumed by the driver). Sidecar unchanged.
Zander's sprite and all other accepted art untouched.

## Checks run

  .venv/Scripts/python.exe tools/make_percy_battle_r15.py
    nes_check True, 8 colours, wrote 168x32 sheet.
  .venv/Scripts/python.exe tools/sync_art.py --no-project
    copied 1 png. sha256 source and mirror both
    f07830fb28aabbfea8dec3e3d61cb519a15aaeaa868df9b30e1c05946425386c
    (art lane 2 sheet was 8f1e6d05..., recolour sheet was
    fda04c13...)
  pytest tests/test_r15_percy_battle.py
    tests/test_battle_room_sprites.py tests/test_sync_art.py
    tests/test_scene_palettes.py: 32 passed, 2 xfailed
    (both pre-existing xfails). Pins sheet size, R12 box fit
    per frame, steel trident metal with a 5 px shaft run in
    every frame, black flintlock pixels in every frame,
    wardrobe colours with beard ginger below the hair,
    nes_check, hash pin, art lane 2 and recolour hashes
    different, source equals mirror.

## Acceptance

  Judge ACCEPT on the wired sheet: NO. Attempt 1 REJECTED by
  Meta and Gemini (quoted above). Attempt 2 REJECTED by Meta,
  Gemini TimeoutError (quoted above). Two honest conversion
  attempts are spent, so this lane ends PARTIAL per the brief.
  Remaining honest fixes need new source art (a strip whose
  poses 1 to 3 show the pistol projecting past the body and
  whose face is larger in frame), not more conversion.
  New test passes: yes, 32 passed with the battle sprite pins.
  Contact sheet before and after at 4x: yes,
    knowledge/round2-2026-12-02/contact-r15-percy.png (1344x271).
  Source and build copy hashes match: yes, both
    f07830fb28aabbfea8dec3e3d61cb519a15aaeaa868df9b30e1c05946425386c.
