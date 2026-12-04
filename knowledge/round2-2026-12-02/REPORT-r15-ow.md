# R15 ow: Percy overworld sprite report

## Root cause

Verified in tools/make_r5_percy.py before the fix: the sheet was pasted
as base, step, base, step, base, step, mirrored base, mirrored step.
That puts the down pose in the up and right slots and a mirrored down
pose in the left slot. The engine order in pp_world_dir_row is down, up,
right, left, two frames each, so up showed a face walking away and
right showed a front pose. The old sheet also had opaque bbox touching
x=0, x=128 and y=24, so the trident, shoulder and feet sat on frame
edges and read as chopped.

## Fix

tools/make_r5_percy.py now builds the sheet in engine order:
down idle, down walk, up idle, up walk, right idle, right walk,
left idle, left walk. Every pose is derived deterministically in code
from the fitted base frame. Down keeps the hand placed eye and beard
pixels, placed relative to the fitted head block and only on the down
frame. Up fills the head block with brown hair mass, so no skin or eye
pixel remains, with body and trident untouched. Right puts hair mass
on the back half of the head block, skin on the front half, one eye
pixel at the front and beard colour under the front chin. Left mirrors
right, idle and walk. Walk frames are the sprite_pipe bob, quantised
and tile enforced.

fit_margin crops to the opaque bbox, shrinks it to fit a 14x22 box
inside the 16x24 frame with nearest neighbour pixels, centres it
horizontally and anchors the idle bottom at row 23, one row above the
frame edge. Walk frames are fitted with bottom 22, so the bob lift
survives. PP_PERCY_DY semantics are unchanged. The R5 16x24 exception,
per character palette and nes_check legality are kept. The builder
prints percy_ow_r3 128x24 colours=6 ok=True and wires the datafiles
mirror through the repo sync tool.

## Tests

New tests/test_r15_percy_ow.py pins: sheet 128x24 with sidecar 16x24
and 8 frames, every frame bbox inside the frame with at least 1 px
margin, idle feet bottom at 23 and walk bottom at 22, the four idle
frames pairwise different, up with no face pixels in the top half,
right as a profile with skin, down carrying hand placed eye and beard
pixels, left mirroring right, and frame order parsed from
pp_world_dir_row.

Run: .venv/Scripts/python.exe -m pytest tests/test_r15_percy_ow.py
tests/test_r4_percy.py tests/test_quay_collision.py -q -p
no:cacheprovider
Result: 24 passed, 1 warning (pre existing Pillow getdata
DeprecationWarning in test_r4_percy.py). No game window was launched.

## Contact sheet and hash proof

knowledge/round2-2026-12-02/contact-r15-percy-ow.png shows all 8
Percy frames at 4x and 8x with labels, next to the 8 Zander frames at
4x for scale. Vision check on the sheet: down, up, right and left read
as distinct directions, up shows the back of the head with no face,
right is a side profile, left is its mirror. Pixel bbox checks above
prove no frame touches a frame edge.

SHA256 game/sprites_src/chars/percy_ow_r3.png:
143ee8a8dcc082a677da7ba18bfb74618a27a8332fa26d61f851dd854e8b4b63
SHA256 game/datafiles/art/percy_ow_r3.png:
143ee8a8dcc082a677da7ba18bfb74618a27a8332fa26d61f851dd854e8b4b63
Match: True, checked by knowledge/round2-2026-12-02/diag_r15_ow_hash.py.

## Files changed

tools/make_r5_percy.py, game/sprites_src/chars/percy_ow_r3.png,
game/sprites_src/chars/percy_ow_r3.json,
game/datafiles/art/percy_ow_r3.png (via the builder sync),
tests/test_r15_percy_ow.py,
knowledge/round2-2026-12-02/REPORT-r15-ow.md,
knowledge/round2-2026-12-02/contact-r15-percy-ow.png,
knowledge/round2-2026-12-02/diag_r15_ow_inspect.py,
knowledge/round2-2026-12-02/diag_r15_ow_base.py,
knowledge/round2-2026-12-02/diag_r15_ow_contact.py,
knowledge/round2-2026-12-02/diag_r15_ow_hash.py.
No other art was touched, especially not Zander.
