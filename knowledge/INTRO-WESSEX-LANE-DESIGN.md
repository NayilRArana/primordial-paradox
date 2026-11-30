# INTRO-WESSEX-LANE: the map, its real basis, and its dialogue

Card `t_def3d8fc`. 2026-11-20. gamedev. Revised after review. Two claims in the first version were wrong and both are
corrected here rather than quietly replaced: the extract path did not exist, and a land parcel was read as a building.

## 1. The real place, measured

Two extracts, both on disk beside this page, cited by byte size so every number below can be re-derived:

| file | bytes | contents |
| --- | --- | --- |
| `data/reference/intro-wessex-lane/osm-wessex-lane.json` | 72,917 | 67 elements: named parcels, roads, one cemetery, one golf course. Overpass base 2026-11-20T08:39:21Z |
| `data/reference/intro-wessex-lane/osm-wessex-buildings.json` | 921,856 | 1,106 building footprints, bbox 50.9330, -1.3820 to 50.9425, -1.3700 |

### The correction that matters

The first version described "Montefiore Hall, 213 by 399 m, 86 outline points" as a multi wing building. It is not a
building: its tags are `landuse=residential`. It is the hall **site**, and the 86 points are the parcel boundary. The
same is true of `Connaught` (33 points) and `South Stoneham` (58 points). Only two elements in the first extract carry
`building=*`, and both are small: South Stoneham House at 34.7 by 23.6 m, and a surgery.

Re-measured properly, shoelace area against bounding box:

| parcel | bbox | area | fill ratio | kind |
| --- | --- | --- | --- | --- |
| Montefiore Hall | 213 x 399 m | 41,978 m2 | 0.493 | landuse residential site |
| Connaught | 171 x 192 m | 26,054 m2 | 0.793 | landuse residential site |
| South Stoneham | 321 x 227 m | 33,312 m2 | 0.456 | landuse residential site |

Montefiore to Connaught centroid separation: **213 m, of which 213 m east and 10 m south**.

### What is actually built on Montefiore

Point in polygon against the parcel ring, using the 1,106 real footprints:

- **24 buildings** inside the Montefiore parcel.
- Combined footprint **20,933 m2 of the parcel's 41,998 m2**, so about half the site is open ground.
- They are separate blocks, not one outline. Named ones, four storeys except where noted: B 36 x 77, A 24 x 43,
  F 29 x 35, H 29 x 34, D 29 x 33, G 29 x 33, X 28 x 35, C 28 x 32, N 35 x 24, and The Boiler House 33 x 24 at one.
- Connaught holds 21 buildings, including K Block 72 x 39, a Dining Room 31 x 55, and Q, R, L, M, N, P, S and D blocks
  of 17 to 38 m.

**This changes the courtyard decision and the reason for it.** There is no enclosed courtyard on the Montefiore site.
There is a loose cluster of 24 four storey blocks on a long diagonal band with half the ground open between them. The
map therefore gets a **widening between two blocks with lawn and bins**, which is what the site is, not a formal
enclosed square, which it is not. The layout survives the correction; the sentence that justified it does not.

## 2. Photographs and their licences

All three verified as images by magic bytes (JPEG `FF D8 FF`). Six further candidates were rejected because Wikimedia
served an HTML error page, and were deleted rather than left beside the map.

| file | source | author | licence | size |
| --- | --- | --- | --- | --- |
| photo-03.jpg | Commons, Montefiore halls of residence, geograph 1974863 | **Hugh Venables** | **CC BY-SA 2.0** | 1600x1200 |
| photo-05.jpg | Commons, Montefiore House 3 | **Supposed** (English Wikipedia) | CC BY-SA 3.0 | 2592x1944 |
| photo-07.jpg | Commons, Wessex Lane Halls from Skybus | **Severecci** | CC BY-SA 3.0 | 3648x2736 |

Both licences require attribution, so these three names go into `CREDITS.md` in the same commit that first uses the
photographs as a basis. The first version of this table said CC BY-SA 3.0 for photo-03; photos.json records 2.0.

## 3. The palette, sampled from the pixels

No source states a brick colour, so it was measured: 12 colour median cut plus a 3 by 3 region mean, recorded in
`palette-from-photos.json`.

| role | measured |
| --- | --- |
| brick, shadow | #4C3023, #62402D |
| brick, lit | #8B817C, #92857F |
| pale render and panel | #E0DEDB, #DCDEF3 |
| roof grey | #50514D, #393A39 |
| lawn and hedge | #67715C, #414B3E |
| path and asphalt | #464B4B, #4C4C48 |

These map onto `data/nes_palette.json` roles rather than being used raw. Which NES slot each becomes is recorded in
the tileset sheet, and the sheet is the authority.

## 4. Scale and size

At 16 px per tile a screen is 16 tiles wide. One tile per metre would put 16 m on a screen, so the compression is
deliberate and stated:

    1 tile = 5 m of ground, one screen = 80 m, the intro map = 40 x 32 tiles = 200 x 160 m

At that scale a real block of 29 by 33 m is 6 by 7 tiles, and the 213 m parcel is 43 tiles across, so the map covers
the parcel's northern half at a readable size rather than shrinking 399 m into 80 tiles.

## 5. Layout, screen by screen

Screen 1, approach (rows 24 to 31, the bottom strip). Wessex Lane runs left to right along the bottom walkable band.
Kerb, a bike rack with one wheel-less bike, two bins against a block wall, the hall sign. The sign is the first point
of interest and stands on the door's own row, per rule 3.

Screen 2, the widening (rows 10 to 23, centre). Two four storey blocks flank the path, lawn and bins between them,
the laundry door at the far side. Open width 8 tiles, above the 2 tile floor in rule 4b and inside the 8 tile
spacing of rule 1. Connaught is drawn as a distant roofline at the top edge, non walkable, never on the route: the
rule 2 landmark you see and do not visit, 213 m away in reality.

Screen 3, room 4.12 (rows 2 to 9, top left). Bed, desk under the window, wardrobe with a swollen door, the card. 6 by
5 tiles of floor, one door, which is the whole room and enough for the beat.

## 6. The seven rules, and what will be measured

| rule | how this map satisfies it | measurement to run |
| --- | --- | --- |
| 1 POI spacing | sign, laundry door, room door, card: four POIs across three beats | BFS, max distance to nearest POI at most 8 on the critical path |
| 2 landmarks | Connaught roofline on the approach; the taller B block on the widening | viewport count per screen, at least 1 |
| 3 exits | sign one tile from the entry prompt on the kerb row; laundry and room doors in view from the last turn | door in viewport, or sign within 2 tiles on the same row |
| 4 collision | widening 8 wide, room 6 by 5, no one tile corridor, wall slide untouched | flood fill, pinch scan, walker bot on concave corners |
| 5 doors | kerb to widening, widening to room: landing walkable, facing open space, pairs symmetric | enumerate pairs |
| 6 readability | brick with a lit top edge for walls, flat fill for floor, distinct silhouette when blocked | adjacency compare of class and palette role |
| 7 NPC spacing | Konrad 3 tiles from the kerb prompt, then 4 from the laundry door, never on a pinch tile | pairwise distance at least 2 |

## 7. Dialogue, full text

Seven abusive lines, marked so the count is checkable. Line 6 is rewritten on review: the first version told the
player that Konrad had paid for the doors, the approved line shows ownership without the boast.

### intro_wessex_approach

    * Wessex Lane. Two wings of red brick, a lawn, a bike rack with one bike missing a wheel.
    * A man is standing at the gate with a box he has not put down.
    konrad  "Montefiore. Fourth block. You are in the small room."
    zander  "The letter said the room with the desk under the window."
    konrad  "I wrote the letter. I asked for the small one."
    * He lifts the second box without being asked, and does not hand it over.
    konrad  "Your brother had a first from Cambridge by your age."
    konrad  "You will not be the second disappointment in this family."        [abusive 1]
    * He walks in without looking back to see whether you follow.

### intro_wessex_courtyard

    * A square of lawn between two blocks. Bins. A door marked LAUNDRY.
    konrad  "Eight hours a day. I will know the hours you keep."                [abusive 2]
    zander  "I have a timetable."
    konrad  "You have a timetable I have seen."                                [abusive 3]
    * He does not raise his voice. That is the part that lands.
    konrad  "Second year you will have a paper. Not a hope of one. A paper."    [abusive 4]
    * Somewhere above, a window closes.

### intro_wessex_room

    * Room 4.12. A bed, a desk under the window, a chair, a wardrobe with a swollen door.
    konrad  "The desk faces the wall so the window cannot distract you."
    zander  "I can turn it."
    konrad  "You can. You will not."                                           [abusive 5]
    * He squares the last box to the wall with his foot.
    konrad  "Every door in this building opens to my key."                     [abusive 6]
    * The radiator ticks. It stops while he is speaking.
    konrad  "Do not embarrass me in front of people who matter."               [abusive 7]
    * He leaves. The door does not quite close.
    * On the desk, a card in his hand: MONTE FIORE, 4.12.
    zander  "Right."

Three touches plant him as the eventual final boss rather than a strict father: the building answers to him before
the player does (the radiator stops while he speaks), every door opens to his key, and he leaves a card carrying his
own name for the room, which is the object the player meets again.

## 8. Not done yet

Tileset art, the map row, the room, the scene wiring, the three screenshots and the build output. Nothing gameplay
side is committed until those exist and boot.
