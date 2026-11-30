# Ember art scores, before and after the 4 colour character pass (2026-12-01)

Source of the change: knowledge/CHAR-ART-4COLOUR-2026-12-01.md. Before = `*.bak-20261201-charart3`, after = current `game/sprites_src/chars/*.png`; 6x upscaled on grey, 5 votes, median, `tools/ember_score.py` sprite rubric. Scores are the model's, 1 to 10; spread is max minus min across votes. Not applied to anything.

| sheet | before overall | after overall | change |
| --- | --- | --- | --- |
| hadrian_ow_v2 | 2.6 | 3.6 | 1.0 |
| konrad_ow_v2 | 2.6 | 3.6 | 1.0 |
| percy_ow_v2 | 2.4 | 3.4 | 1.0 |
| sailor_ow_v2 | 2.8 | 3.6 | 0.8 |
| uriel_ow_v2 | 2.6 | 3.8 | 1.2 |
| zander_ow_v2 | 2.6 | 4.2 | 1.6 |
| zeus_ow_walk8 | 2.4 | 4 | 1.6 |

Mean over 7 sheets: before 2.57, after 3.74.

## hadrian_ow_v2

before: NES_READABILITY 3, PALETTE_COHESION 2, SILHOUETTE 3, OUTLINE 2, ANIMATION_POTENTIAL 3
after: NES_READABILITY 3, PALETTE_COHESION 5, SILHOUETTE 4, OUTLINE 3, ANIMATION_POTENTIAL 3
Fixes still asked for on the after sheet:
- In frames 3 and 4 the black hair mass drops to chin level and erases the face, so cut the bottom 4 pixel rows of hair in those frames and restore an 8 pixel wide skin rectangle with 2 black eye pixels
- In every frame the white trouser legs and black feet sit in identical columns, so in frames 2, 4, 6 and 8 shift the left foot 2 pixels left and the right foot 2 pixels right and add 1 black pixel notch between the legs
- The white staff pole beside the first sprite is a 2 pixel wide white line on the grey backdrop with no dark separation, so add 1 black outline pixel on each side of the pole and widen its top head to 6 pixels

## konrad_ow_v2

before: NES_READABILITY 3, PALETTE_COHESION 3, SILHOUETTE 2, OUTLINE 2, ANIMATION_POTENTIAL 3
after: NES_READABILITY 4, PALETTE_COHESION 3, SILHOUETTE 4, OUTLINE 3, ANIMATION_POTENTIAL 4
Fixes still asked for on the after sheet:
- In the far left down facing frame, widen the mouth below the eyes from a 2 pixel black blob to a 4 pixel wide 1 pixel tall black line and move it down 1 pixel so it separates from the pale chin block at NES scale.
- In the third frame from the left up facing frame, add a 2 pixel wide pale neck pixel row at the bottom centre of the solid black hair block so the head separates from the orange back instead of merging into one black mass.
- In the fifth frame from the left side facing frame, add 1 pale pixel protruding right at the middle height of the white face rectangle for a nose and add a 1 pixel black vertical line between the orange arm and the yellow torso so the arm does not read as part of the jacket.

## percy_ow_v2

before: NES_READABILITY 2, PALETTE_COHESION 3, SILHOUETTE 2, OUTLINE 2, ANIMATION_POTENTIAL 3
after: NES_READABILITY 4, PALETTE_COHESION 4, SILHOUETTE 3, OUTLINE 3, ANIMATION_POTENTIAL 3
Fixes still asked for on the after sheet:
- In the leftmost down facing frame, remove the two lowest rows of black hair pixels directly above the peach face tile and move the single black eye pixel one pixel lower, so the head tile uses only black hair, peach skin and its dark outline instead of merging into one black blob.
- In the white tunic on the down facing frames, replace the central black belt pixel with a two pixel wide horizontal blue belt row and remove the second blue pixel under the left arm, so the body tile stays within white, blue and black outline only and does not reuse the head hair black.
- In the rightmost side facing frame, add one dark outline pixel to the left edge of the white staff shaft in every row and shift the front blue leg pixel one pixel forward while shifting the rear blue leg pixel one pixel backward in the alternate side frame, so the staff separates from the grey surround and the walk cycle reads at 1x NES scale.

## sailor_ow_v2

before: NES_READABILITY 3, PALETTE_COHESION 4, SILHOUETTE 3, OUTLINE 2, ANIMATION_POTENTIAL 2
after: NES_READABILITY 4, PALETTE_COHESION 5, SILHOUETTE 3, OUTLINE 4, ANIMATION_POTENTIAL 2
Fixes still asked for on the after sheet:
- Frames 5 to 8 repeat the front face from frames 1 to 4 so move the two black eye pixels and the black mouth pixel one pixel to the right edge of the skin area to make a true side profile
- The white marking across the blue chest in all eight frames is one solid blob so carve a one pixel black vertical divider through its centre and delete its lowest white pixel to suggest crossed arms or a belt buckle instead of a chest emblem
- The white cap brim in frame 1 and frame 2 is a solid white bar with no black separation from the skin forehead so change the bottom row of the cap from white to black across the full cap width to separate hat from face

## uriel_ow_v2

before: NES_READABILITY 3, PALETTE_COHESION 2, SILHOUETTE 3, OUTLINE 3, ANIMATION_POTENTIAL 2
after: NES_READABILITY 4, PALETTE_COHESION 4, SILHOUETTE 5, OUTLINE 3, ANIMATION_POTENTIAL 3
Fixes still asked for on the after sheet:
- Frames 3 and 4 back view solid white head oval: add a 1px black outline along the top and side edges of the hair and add a 2px NES light grey shade column on the right side so it does not read as a blank bald mask.
- Frames 1 and 2 front view white trousers: the single central black stripe reads as one black leg, so replace that centre column with transparent pixels between the legs and add black outer edge pixels on both legs.
- Frame 5 side view left shoulder and grey cloak top edge blend into the grey backdrop: recolour the top 2px row of the cloak to NES black to create a separated shoulder line and roof like silhouette against the backdrop.

## zander_ow_v2

before: NES_READABILITY 3, PALETTE_COHESION 2, SILHOUETTE 3, OUTLINE 2, ANIMATION_POTENTIAL 3
after: NES_READABILITY 4, PALETTE_COHESION 6, SILHOUETTE 5, OUTLINE 3, ANIMATION_POTENTIAL 3
Fixes still asked for on the after sheet:
- In the third frame from the left the back view hair is a solid black block merging into the black jacket outline, so change the bottom centre 2 pixels of that hair block to the peach skin colour used in frame one to separate the head from the torso
- In the fifth frame from the left the side profile nose sticks out 2 peach pixels with a black pixel floating beside it, so delete the lower protruding peach pixel and move the eye black pixel 1 pixel right into the face edge
- In the first frame on the left the open mouth is a 3 pixel wide black rectangle under the eyes, so replace the left and right mouth pixels with peach and leave a single black pixel in the centre

## zeus_ow_walk8

before: NES_READABILITY 3, PALETTE_COHESION 2, SILHOUETTE 3, OUTLINE 1, ANIMATION_POTENTIAL 3
after: NES_READABILITY 4, PALETTE_COHESION 5, SILHOUETTE 4, OUTLINE 3, ANIMATION_POTENTIAL 4
Fixes still asked for on the after sheet:
- On the first down facing sprite, the solid black hair block has no highlight and merges with the black eyes, change the two centre pixels on the second hair row from black to dark blue and keep the eyes as single black pixels.
- On the front sprites, the white shirt shoulders use white pixels that vanish against the grey backdrop, change the outermost shoulder pixel on each blue sleeve from blue to white and add one black outline pixel under each sleeve.
- On the side view sprites in the middle of the row, the profile face shows skin with no eye pixel, insert one black pixel for the eye one pixel back from the nose tip and change the bottom pixel of the rear leg from black to white for a shoe.

Environment and map art: no new map renders had landed when this ran; run `python tools/ember_score.py IMG --rubric environment --votes 5` on them when they do.
