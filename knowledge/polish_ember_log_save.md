# Save card Ember log 2026-11-30

## A deadpan JRPG on a 1940s style ship has a glowing crystal star that saves the game. Give a numbered list of 5 short lines (max 27 characters each) the player reads when they touch it, plain text.
1. Star hums. Game saved.
2. Crystal cold. No warmth.
3. Deck still. Time paused.
4. Fog outside. Ignore it.
5. Coffee cold. Continue.

## Give a numbered list of 4 short deadpan lines (max 27 characters each) shown after the player saves and is healed at a glowing star.
1. Saved. HP restored.
2. You are now adequate.
3. Progress noted. Continue.
4. The star remains glowing.

## Give a numbered list of 5 short NES menu labels (max 12 characters each) for choosing one of three save files, an empty file, a damaged file, and an overwrite warning. Plain text.
1. F1 OK
2. F2 EMPTY
3. F3 DAMAGED
4. NEW FILE
5. OVERWRITE!

## vision critique of save_star_ow sheet
1.  **Reads as crystal/diamond, not star:** The fat, rounded 4-pointed blob silhouette is identical to a gem - a star needs longer, sharper, concave points.
2.  **Too small for a save point:** At ~8-10px in a 16x16 cell there's too much empty padding and no room for glow/outer sparkle to sell it at 1x NES scale.
3.  **Animation is barely visible:** Only 1-2 white pixels orbit, and the black outline + core never change - at speed it will look like a static blue diamond with flicker.
4.  **Fix the silhouette:** Stretch the vertical/horizontal tips by 1-2px, pinch the waist, add white specular in the core - keep the cyan fill, lose the flat diamond.
5.  **Fix the animation:** Make the sparkle 2-3px, pulse the core size/brightness per frame, and make a sparkle loop around a tip - not just slide around the edge.

