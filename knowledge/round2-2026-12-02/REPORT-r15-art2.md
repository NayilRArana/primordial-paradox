# R15 Percy battle sprite, art lane 2: report

Date: 2026-12-04. Lane: r15-art2. Sheet: game/sprites_src/chars/percy_battle.png.

## Verdict up front

This lane produced genuinely new model drawn Percy battle art,
not a recolour. Five edit candidates were drawn, two of them
judged ACCEPT at strip level, and the ACCEPT strip (C) was
converted, wired, synced and tested. The wired sheet judge,
however, REJECTED the converted 168x32 sheet twice, on weapon
legibility at 24x32. Quoted in full below. Do not treat this
sheet as fully accepted until a wired judge returns ACCEPT.

## Judge verdicts, quoted verbatim

Candidate strips (ART-RESULTS.jsonl):

  r15-art2-percy-strip-a, meta (2026-12-04 13:56:13):
  "ACCEPT -- All 7 poses show the stocky ginger-bearded Percy
  in a navy Royal Navy uniform with rank stripes and white
  shirt, with no armour or fantasy costume, each clearly
  holding a steel trident in one hand and a flintlock pistol
  in the other in consistent 8-bit NES pixel art style and
  scale."
  r15-art2-percy-strip-a, gemini: "REJECT. The character is
  rendered in a modern 16-bit pixel style rather than an 8-bit
  NES style, the flintlock pistol is brown wood rather than
  black, and the trident is not held in hand in the final
  pose."

  r15-art2-percy-strip-b, meta (2026-12-04 13:57:41):
  "REJECT -- the sixth pose is missing the flintlock pistol,
  so both weapons are not clearly visible in all 7 poses."
  r15-art2-percy-strip-b, gemini: "FAILED TimeoutError"

  r15-art2-percy-strip-c, meta (2026-12-04 14:00:56):
  "ACCEPT -- No armour or fantasy costume is present, and all
  7 poses show the stocky ginger-bearded man in the matching
  modern Royal Navy uniform with white shirt and rank
  stripes, both a large steel trident and a large black
  flintlock pistol clearly visible in consistent 8-bit NES
  pixel art style and scale."
  r15-art2-percy-strip-c, gemini: "FAILED TimeoutError"

  r15-art2-percy-strip-d, meta (2026-12-04 14:06:13):
  "REJECT -- the steel trident is carried on the back behind
  the shoulder, not large and clearly visible in one hand in
  every pose as required."
  r15-art2-percy-strip-d, gemini: "FAILED TimeoutError"

  r15-art2-percy-strip-e, meta (2026-12-04 14:10:54):
  "REJECT - In pose 6 the flintlock pistol is missing from
  the other hand, so both the steel trident and black
  flintlock are not large and clearly visible in every one
  of the 7 poses."
  r15-art2-percy-strip-e, gemini: "REJECT, as the flintlock
  pistol is missing from the character's hand in the sixth
  pose."

Wired sheet (converted 168x32, contact sheet versus Zander):

  judge-r15-art2-percy-battle-wired, meta (2026-12-04
  14:04:08): "REJECT -- The new Percy sheet at top right is
  not in the same 8-bit style/scale as the Zander sheet below
  and does not show both a trident and a flintlock pistol in
  every one of its 7 poses."
  judge-r15-art2-percy-battle-wired, gemini:
  "FAILED AIError"

Wired sheet beside the refs (judge composite v1 and v2):

  judge-r15-art2-percy-battle-wired-refs, meta (2026-12-04
  14:08:36): "REJECT: The top 7-pose sheet does not show
  both a trident and a flintlock pistol in every pose and
  does not match the reference's stocky ginger-bearded Percy
  in 8-bit scale/style."
  judge-r15-art2-percy-battle-wired-refs, gemini: "REJECT.
  The top sprite sheet fails to consistently depict both a
  trident and a flintlock pistol across all seven poses, and
  the bottom-right reference image is a detailed digital
  portrait rather than an 8-bit NES battle sprite reference."

  judge-r15-art2-percy-battle-wired-v2, meta (2026-12-04
  14:14:01): "REJECT -- the top sheet does not consistently
  show both a trident and a flintlock pistol in all 7 poses
  and its clean-shaven orange-haired Percy does not match
  the bearded accepted reference in appearance or details."
  judge-r15-art2-percy-battle-wired-v2, gemini: "REJECT.
  Pose 2 of the new sprite sheet is missing the trident, and
  the Zander reference art is an anime portrait rather than
  an 8-bit NES battle sprite."

## What changed

Five model edit jobs (A, B, C, D, E) with percy_battle_1.png
and zander_battle_1.png as sources. A and C were judged
ACCEPT at strip level; B, D and E were REJECTED for a missing
pistol in one pose or a trident carried on the back. Strip C
was picked. tools/make_percy_battle_r15.py now converts the
strip: black background matte with hole fill (true black
only, so dark navy survives), 7 pose bands, each pose scaled
to fill the slot height, staged downscale (BOX average, snap
to PERCY_BOSS_PALETTE, NEAREST), local per tile solver with
dominant colour restore, nes_check gated write. First
conversion used one shared scale; the wired judge REJECTED
it, so the script was changed to per pose height fill and the
sheet rebuilt. Mirrored with tools/sync_art.py --no-project.

Files written: game/sprites_src/chars/percy_battle.png
(168x32, 8 colours),
game/datafiles/art/percy_battle.png via sync,
tools/make_percy_battle_r15.py (rewritten for model art),
tests/test_r15_percy_battle.py (new hash pin, weapon and box
fit checks at the new geometry, old recolour hash asserted
different), knowledge/round2-2026-12-02/contact-r15-percy.png
(old sheet beside new wired frames at 4x, Zander below,
1344x271), diag_r15_art2_*.py diagnostics, candidate strips
in knowledge/round2-2026-12-02/art/. Sidecar unchanged.
Zander's sprite and all other accepted art untouched.

## Checks run

  .venv/Scripts/python.exe tools/make_percy_battle_r15.py
    nes_check True, 8 colours, wrote 168x32 sheet.
  .venv/Scripts/python.exe tools/sync_art.py --no-project
    copied 1 png. sha256 source and mirror both
    8f1e6d055673257b986f219fbb2cfe59fa58bf711918a91f945286a280fcca1b
    (recolour sheet was fda04c13b6caa588ff034e89d2766681d0ec8f65986d0b9f568120fbacb88165)
  pytest tests/test_r15_percy_battle.py
    tests/test_battle_room_sprites.py tests/test_sync_art.py
    tests/test_scene_palettes.py: 32 passed, 2 xfailed
    (both pre-existing xfails). Pins sheet size, R12 box fit
    per frame, steel trident metal and black flintlock pixels
    in every frame, wardrobe colours, nes_check, hash pin,
    old recolour hash different, source equals mirror.

## Acceptance

  Judge ACCEPT on style, wardrobe, both weapons in every
    pose, on genuinely new model drawn art: strip level yes
    (strip C, meta, quoted above). Wired sheet level no,
    REJECTED twice (quoted above) on weapon legibility and
    beard detail at 24x32. Not fully accepted.
  New test passes: yes, 32 passed with the battle sprite pins.
  Contact sheet before and after at 4x: yes,
    knowledge/round2-2026-12-02/contact-r15-percy.png (1344x271).
  Source and build copy hashes match: yes, both
    8f1e6d055673257b986f219fbb2cfe59fa58bf711918a91f945286a280fcca1b.
