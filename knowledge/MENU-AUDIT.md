# Menu audit, Phase I (2026-12-13)

Method: tools/menu_audit.py draws each menu as a PNG mock (D:\Remote-Inbox\pp-win\menu-audit\*.png, 2x) with the game's real font sheet, window sheet and cursor at the coordinates the GML draw code uses, and checks every drawn string against the window's inner width (x 16 to 240, 28 columns) and the font's glyph set. The mocks use sample data; they were not captured from a running game.

| Menu | Cursor | Text fit | Spacing | Back and hints | Problems found | Status |
|---|---|---|---|---|---|---|
| Pause (items) | ">" at the row, visible | fits (names 20 cols) | 8 px rows, HEAT/MERCY crowded under the stats | "Z EQUIP  RIGHT OBJECTIVES" at the bottom; no explicit "ESC close" | no close hint on the page | not fixed (hint line is full at 25 columns) |
| Pause (equip) | triangle and E mark | fits (fit helper trims values) | dense compare table | "ESC back" shown | none new | ok |
| Objectives | arrow "*" on the first open goal | fits 28 columns | was packed with no gaps | "LEFT or ESC back"; "UP DOWN SCROLL  LEFT BACK" when it scrolls | goals ran together; four goals overflow the frame once Percy is gone | FIXED: one block per goal, a blank row between, 19 row window with UP and DOWN scroll |
| Battle command band | cursor sprite beside the label | fits (labels 5 columns) | six labels in two rows | held weapon line "HELD: name" under it | none | ok |
| Battle item menu | cursor sprite | fits | 10 px pitch | cancel is X (shown on the command band only) | no on screen back hint | not fixed |
| Shop | cursor sprite at the row | footer was 29 columns, 8 px past the box | 12 px rows, description below | footer names Z, the arrows and X | footer overflowed the window | FIXED: "Z BUY LEFT/RIGHT SELL X EXIT" (28) |
| Title slot list | text only (Z CHOOSE X BACK) | fits | 20 px rows | "Z CHOOSE   X BACK" shown | no cursor sprite on slot rows (selection by text only) | not fixed |
| Title settings | cursor on BACK | fits | placeholder: "SETTINGS ARE ON SHORE LEAVE" | BACK | the options screen has no options; it is a struck placeholder | not fixed (needs a decision from Nayil) |
| Title overwrite confirm | none drawn in the mock | 31 columns centred (fits the frame, no window) | centred rows | YES and NO | tight to the frame edges | ok |
| Choice boxes (dialogue, fight ask) | cursor sprite beside YES/NO | fits | choices appear 12 steps after the text completes (PP_CHOICE_ARM_STEPS) | no back; NO is the safe answer | none | ok |
| Battle messages | "PRESS Z TO CONTINUE" prompt | pages of 28 columns | n/a | n/a | boards used to close by themselves after the crawl | FIXED: every board waits for a fresh confirm press (tests/test_message_confirm.py) |

Not verified: touch and pad hints, the stance intro screens and the dodge arena HUD (not menus). The mocks are drawn from the code's coordinates, so a real capture could differ in pixels.
