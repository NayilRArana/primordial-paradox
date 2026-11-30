# MAP-STYLE-GUIDE: how Primordial Paradox draws a town, a quay and a ship

Written 2026-10-27 after Nayil rejected the Town Quay render ("those maps don't look like ANYTHING a human would design"). Frame: 256 by 240 base resolution, 16 by 16 tiles, one screen = 16 by 15 tiles, NES style B, free 8 direction movement with wall sliding. Companion documents: LEVEL-DESIGN-PLAYBOOK.md (rules a tool can check), JRPG-LESSONS.md, MAP-AUDIT.md (what is wrong now). The playbook says how a map must walk. This guide says how it must look and which parts it is built from.

How it was made. Reference maps were downloaded to D:\Temp\ref_maps (outside the repository; copyrighted images are studied locally and none is in the repo), cut into contact sheets with a tile grid overlay (a line every 5 tiles) and looked at one by one. Numbers marked "measured" come from those renders: image size divided by 16 gives the tile grid, footprints were counted against the overlay, so read them as plus or minus half a tile. Numbers marked "Crosley" come from a published measurement of sixteen Pokemon towns (source G7). Per-map notes (text only) are in knowledge\map-study\*.md.

Not studied directly, said plainly: Pokemon Gen 4 and 5 towns (Bulbapedia refuses automated download with HTTP 403 and VGMaps holds only region level JPGs for them), Cerulean and Celadon (downloaded, not examined), Undertale Waterfall, Hotland and Home, Chrono Trigger towns, FF7 to FF10 and Deltarune towns (pre-rendered or single screen art: they teach composition, not tile grammar). Everything in those files marked "from memory" is not a measurement.

---

## 0. The ten rules (if you read nothing else)

1. A building is a rectangle or an L, 3 to 9 tiles wide and 4 to 6 tall, with a 2 row roof, 1 to 3 wall rows and one door on its bottom row. No blobs, no staircase outlines, no slab wider than 9 without a roof break. (Every building in every reference map.)
2. Street width is a constant per street class: main 4, side 3, alley 2, door apron 2 by 2. Never 1. A street does not change width along its length.
3. Every front faces south (or the open water side) onto a street or apron. The door is on the bottom row, off centre on houses (column 2 of 4 or 5), centred on public buildings. Its sign is on the same row, 1 or 2 tiles to the right (35 of 35 Pokemon Center and Mart signs do this, Crosley).
4. The shore is a designed edge: straight runs of at least 4 tiles, coping row then wall face then water, a bollard every 3rd tile, steps 3 wide. Buildings never touch water.
5. A pier is an axis. 3 plank tiles wide, rail posts on both sides, a lamp pair at the head, a boat or ship at the end. It points the player at the destination.
6. One landmark per screen, visible from the arrival tile: the terminal gable, the lighthouse, the crane. A landmark is 1.5 times taller than its neighbours or carries the one accent hue.
7. Density is banded: open waterfront, dense core, loose fringe. Building tiles are 10 to 25 percent of a town room, walkable tiles 35 to 60 percent (45 to 65 percent of the dry land) (Pokemon towns: 5 to 22 percent building, 29 to 63 percent walkable, Crosley).
8. Repetition is rhythmic and broken: no more than 2 identical freestanding props in a row; fence, rail and bollard runs stop after 8 at a post, gap or gate; no more than 4 identical wall tiles in a row.
9. Palette discipline: at most 4 hue families per district (ground, roof, wall, water) plus ONE accent reserved for things the player can use (doors, signs, steps, the ship gangway). Nothing decorative may use the accent.
10. Symmetry at nodes (plaza, pier head, terminal), asymmetry in the fabric. Paths lead the eye: the lightest large value on the screen is the route, the arrival axis points at the landmark, every exit is flagged by a sign or a lamp pair.

## Why the current Town Quay fails (measured on overview_after.png, 848 by 918 px = 53 by 56 tiles)

- Buildings are brick slabs with sawtooth edges: the right hand slab is about 27 by 17 tiles, the lower right slab about 15 by 27 tiles, with no roof row, no wall row, no door. Rule 1 is broken by a factor of three.
- Streets are the leftover grey field between slabs, from 1 to 17 tiles wide with no edge. Rule 2.
- Brick runs straight into water along the south west coast in steps of 2 to 6 tiles. Rule 4.
- The only props are about 20 isolated lamp icons and about 15 isolated yellow window icons. Rules 6, 8, 9.
- The pier (quay_pier_before_after.png) is a grey 6 by 8 rectangle with rail fragments, not a boardwalk. Rule 5.

---

# PART A. Building and prop vocabulary (22 archetypes)

Footprints are in tiles (width x height). One tile = 16 by 16 px. The player is 1 tile wide; a door is 1 tile wide (2 or 3 on big public buildings) and the doorstep is a 2 wide by 2 deep walkable apron with a 1 by 1 trigger pad directly under the door tile. All roof and wall tiles are solid. Only D and the pad are triggers.

Glyph legend (use these in every ASCII plan):

```
Buildings   ^ roof ridge row     r roof eave row     C chimney (replaces one roof tile)
            W wall               V wall variant (vertical boards)    P pilaster / corner post
            w window (lit)       D door (accent)     S sign (accent)  A awning / canopy
            G gable, clock or rose window   t ticket window   + finial / cross   k band stripe
Ground      . open ground (grass, dirt)   : paving or cobble   T tree canopy   f fence rail   F fence post   * plaza centrepiece
Water side  ~ water   = coping or rail row   # quay wall face   p pier plank   b bollard   s step
            | pier rail   L lamp head   l lamp pole   h bench   v market counter
Cargo       o crate   O barrel   X container   n tarp pile
Vessels     H hull   d deck   c cabin or bridge   m mast   N funnel   > bow   g gangway
Crane       M mast   J jib (overlay, not solid)   U hook (end of jib)   K base
```

## A1. Cottage, 4 x 4 (the default house)

```
^C^^     roof ridge, chimney in column 2
rrrr     roof eave
wWWw     upper wall, a window at each end
WDWW     ground row, door in column 2 (never the centre of a house)
```
Use for: houses, NPC homes, the backbone of any block (60 percent of enterable buildings in the Pokemon towns are this size). Variants: mirror it; move the chimney to column 3; swap one w for a flower box on the ground row. Palette: roof colour A or B, one wall colour for the whole district. Solid: all 16 tiles except the door pad.

## A2. Terraced house row, 9 x 4 (three 3 wide units)

```
^^C^^C^^^     chimneys sit on the party walls (columns 3 and 6)
rrrrrrrrr
WwWWwWWwW     one window per unit
WDWWDWWDW     one door per unit
```
Use for: a street frontage in the old town. Rules: at most 3 units (9 wide); roof palette alternates A B A; the next terrace starts after a 1 tile gap holding a fence, tree or lamp; every unit has its own door and its own sign or flower box so the row never reads as one slab.

## A3. Shop with awning, 5 x 4

```
^^^^^
rrSrr     the sign tile (an icon: fish, loaf, rope) centred on the eave row
AAAAA     striped awning, two alternating colours
wwDSw     shopfront: window, window, door, sign board, window
```
Use for: market street, the quay road, vendors. Put one barrel or crate pair beside it (outside the footprint). The awning is the only place a second accent-like colour may appear, and it must be a stripe, not a block.

## A4. Warehouse, 8 x 5

```
^^^^^^^^
rrrrrrrr
PwwVVwwP     high windows only, no ground floor windows
PWWVVWWP     V = vertical board variant, breaks the wall run
PWWDDWWP     double door, 2 tiles wide, centred
```
Use for: the working quay behind the cargo apron. Long walls are the usual failure: no more than 4 identical wall tiles in a row, so V and P are mandatory. 8 wide is the limit; a longer warehouse is two warehouses with a 1 tile alley (a loading yard) between.

## A5. Ferry terminal, 9 x 6 (the landmark of the quay)

```
^^^^^^^^^
rrrGGGrrr     G = clock or gable emblem, 3 wide, one tile taller in the art
PwwSSSwwP     S = the word board FERRY, 3 wide
PwwWWWwwP
PAAAAAAAP     canopy over the entrance, 7 wide
PWtDDDtSP     t = ticket windows, DDD = 3 wide glazed doors, S = sign board 2 tiles right
```
Use for: the ferry or ship departure. Doors face the pier root so the walk is terminal door, apron, pier, ship in one straight line. The roof gable must be the tallest silhouette on the first screen.

## A6. Dock office, 5 x 4

```
^^C^^
rrrrr
wWwWw
WWDSW     sign beside the door, same row, one tile right
```
Use for: the dock master, ticket office or customs hut on the quay. Put it at a quay edge corner, door facing the water or the pier root. A notice board (A20) stands in front.

## A7. Lighthouse or tower, 3 x 8

```
=L=     gallery rail and lamp
^^^     cap
WwW
kkk     coloured band
WwW
kkk
WWW
WDW
```
Use for: one per map at most, as the long range landmark visible from the arrival tile. Everything is solid; keep a 2 tile clear lane around it so the player is never hidden behind its upper rows.

## A8. Chapel or church, 5 x 6 (add a 3 x 8 tower for an L shaped church)

```
^^+^^     finial or cross on the ridge
rrrrr
PWGWP     G = rose window
PwWwP
PwWwP
PWDWP     door centred, 2 step apron
```
Use for: the old town node. It stands alone with 2 tiles of open ground on every side and a tree pair; it is the second landmark after the terminal.

## A9. Pub, 6 x 4

```
^C^^C^
rrrrrr
WwWWwW
wwDSWw
```
Use for: the social node of the quay. Two chimneys, lit windows (the warmest tiles on the map), a barrel pair and a bench outside. Door off centre, hanging sign S right of the door.

## A10. Pier, 3 planks wide (7 wide with water margins)

```
==ppp==     coping row; the opening is exactly 3 wide
~|ppp|~
~bpppb~     bollard pair on every 3rd row
~|ppp|~
~|ppp|~
~bpppb~
~|ppp|~
~|ppp|~
~LpppL~     lamp pair at the head
~=====~     end rail
```
Use for: the main boarding pier, 8 to 12 rows long. Jetty (2 wide, up to 6 long, no lamps) for small boats:

```
==pp==
~|pp|~
~bppb~
~|pp|~
~bppb~
~====~
```
Planks alternate light and dark rows (2 tile art) so the pier reads as boards, not a grey strip. The rails are drawn thin and collide only on the outer 4 px so the walkable width stays 3 (2 for a jetty).

## A11. Crane, 5 x 7

```
MJJJU     mast top, jib (overlay, no collision), hook over the water or the ship
M....
M....
M....
KK...     base, 2 x 2, solid
KK...
=====     crane rail painted in the paving
```
Use for: one per quay, beside the warehouses, jib reaching over the ship berth. Only M and K collide.

## A12. Moored boats and the ship

Dinghy 3 x 2, fishing boat 6 x 3, ship 12 x 4 (all drawn side on, bow right):

```
dod        ..m...         ..NN.ccc....
HH>        .cdddd         dddddddddddd
           HHHHH>         HHHHHHHHHHH>
                          ~~~~~~~~~~~~     waterline foam row
```
Use for: boats lie parallel to the quay, hull 1 tile off the quay face, a mooring line is one painted tile. Dinghies near steps, the fishing boat mid quay, the ship at the pier head or the main berth. At most 3 vessels per screen. The ship carries a gangway (A21) at its centre and the accent colour appears on that gangway only.

## A13. Container and crate stack, cargo cluster 7 x 4

```
XXX.oo.
XXX.oo.
.......
.OO.o..
```
Use for: the working quay. A container is 3 x 1 (stack of 2 = 3 x 2, never 3 high). Crates 2 x 2, barrels 1 x 1. A cluster is 2 to 5 items, staggered, never a grid, with a 2 tile lane around it. Cargo sits within 6 tiles of the warehouse door or crane and nowhere else.

## A14. Lamp, 1 x 2

```
L     head (warm, the glow tile)
l     pole, solid base
```
Use for: every 6 to 8 tiles along the quay coping, alternating with bollards; a pair flanks the pier head, the terminal door and every map exit. Never a lone random lamp in a field.

## A15. Bench, 2 x 1

```
hh
```
Use for: promenade pairs, facing the water, 1 tile behind the coping, with a lamp or a tree between pairs. Max 2 benches per screen.

## A16. Tree cluster, 3 x 3

```
TTT
TTT
.T.
```
Use for: map borders (a wall 2 to 3 deep, never a single row), park corners and plaza corners. Three canopy variants, never the same variant twice in a row. Only the trunk tile (bottom centre) is solid; canopies overlay the player.

## A17. Fence, with a gate

```
FfffF..FfffF     posts F, rails f, a 2 wide gate gap
```
Use for: property lines, the edge between road and park, the boundary of the working quay (bollard and chain, b-b-b, in place of rails on the water side). Runs are 3 to 8 between posts; after 8 put a post, gap or gate.

## A18. Steps to the water, 7 x 5

```
=b:::b=     coping row, opening exactly 3 wide, posts either side
~~sss~~     step 1 (light)
~~sss~~     step 2 (mid)
~~sss~~     step 3 (dark, half under water)
~~~~~~~
```
Use for: every quay has 1 or 2 flights, at least 8 tiles apart, one beside the dinghies. Steps are the only place the player may walk into the water, and they are a trigger for the "no swimming" line or a small fishing spot.

## A19. Market stall, 3 x 3

```
AAA     awning, two stripe colours
vvv     counter with goods
.O.     barrel at the front
```
Use for: market squares in 2 by 3 grids of 6 (Slateport) or alone beside a shop. Stalls are never touching: 1 tile between.

## A20. Signboard and fingerpost

```
SS     notice board on two posts, 2 x 1 (text board: FERRY, TICKETS, DOCK OFFICE, NO ENTRY)
```
and a 1 x 2 fingerpost (an arrow tile over a post) at every junction and every map exit. The sign on a door row is the single S tile of A5, A6, A9.

## A21. Gangway, 2 wide

```
==gg==     opening in the coping, 2 wide
~~gg~~
~~gg~~
~~dd~~     ship deck edge
```
Use for: the only walkable link from quay to ship. Sloped planks, rails both sides, a lamp or bollard pair at the quay end.

## A22. Bollard row

```
b..b..b..b..b     one every 3rd coping tile
```
Use for: every straight quay edge. Never contiguous (Vermilion in Red and Blue uses a solid ring of bollards, which reads as a fence, not a mooring line).

---

# PART B. Layout rules with numbers

## B1. Scale

| Item | Rule | Evidence |
| --- | --- | --- |
| Screen | 16 x 15 tiles (256 x 240). GB Pokemon 10 x 9 cells, GBA 15 x 10, Undertale 16 x 12 | measured, source G7 |
| Room size | village 32 x 30 (2 x 2 screens), town 48 x 45 (3 x 3), port town up to 64 x 45 | Pokemon towns 20 x 18 to 40 x 60, FF6 Narshe about 61 x 62 and South Figaro about 55 x 55 (Crosley) |
| Player to building | building is 4 to 9 times the player's width and 3 to 6 times its height | Pokemon 1 cell vs 4 x 4; FF6 16 x 24 sprite vs buildings 7 x 8; Undertale about 1 x 1.5 tiles vs 4.5 x 3.5 |
| Buildings per screen | 3 to 5 in the town core, 1 to 2 on the quay | Pokemon towns have 3 to 12 enterable buildings in 2 x 2 to 4 x 4 screens |

## B2. Street and space widths (tiles)

| Class | Width | Notes |
| --- | --- | --- |
| Main street | 4 | Pokemon median corridor 3 to 7 (Crosley); FRLG Vermilion main route 5; Slateport boulevard 3 |
| Side street | 3 | |
| Alley | 2 | FF6 alleys 2; the playbook floor (rule 4b) is 2 |
| Quay apron | 4 (office and terminal front) to 6 (working quay) | Slateport harbour forecourt 24 x 6 |
| Pier | 3 (jetty 2) | FRLG Vermilion boardwalk 3, RBY Vermilion dock 2, Olivine pier 1 to 2 (those players are grid locked; ours moves freely, so 3) |
| Door apron | 2 wide x 2 deep, pad 1 x 1 | FRLG: flower box beside the door, open apron in front |
| Lane between facing rows | 3 (doors face the lane) | |
| Back lane | 1, filled with fence or trees, not walkable | |
| Plaza | minimum 6 x 5, focal plaza 10 x 7, harbour forecourt 20 x 6 | Slateport about 24 x 6 with a statue; FRLG Vermilion lawn 10 x 6 |
| Gate or exit | 4 wide | |

A street keeps one width from end to end and bends only at right angles (a diagonal quay bend is a staircase of 2 wide, 2 tall steps). Junctions are 4 x 4 or 3 x 3 squares, never a pinch. No walkable corridor on the critical path is narrower than 2 (playbook rule 4b).

## B3. Buildings

| Rule | Value |
| --- | --- |
| Footprint | rectangle or L only; width 3 to 9, depth 4 to 6; L arms at least 3 wide |
| Roof | 2 rows (3 rows when 7 wide or more); wall 1 to 3 rows; door on the bottom row |
| Gap to neighbour | 0 (terrace party wall) or 1 (filled with fence, tree or lamp); 3 or more is an alley; never an empty 2 |
| Facade line | one line per street; one 1 tile step per 3 buildings at most |
| Roof height | vary by one row inside a row of buildings so the skyline is not a ruler |
| Unique silhouette | at least 1 building in 4 on a screen differs (tower, gable, L, canopy) |
| Doors | bottom row, face south or the open side, never onto a wall, tree or water; 1 tile wide houses, 2 to 3 tiles terminal and warehouse |
| Door frequency | first door 10 to 17 tiles from the arrival tile (Pokemon median 12), then one every 8 to 12 tiles along the path |
| Signs | every public door has its sign on the door row, 1 or 2 tiles right (35 of 35 Pokemon signs); building name signs 2 tiles left or right |

## B4. Blocks, symmetry, repetition

- A block is 8 to 16 tiles long and 6 to 10 deep: one or two rows of buildings, doors toward the street, a 1 tile back lane. Terraced rows break after 9 tiles.
- Symmetry is allowed at nodes only: the plaza, the pier head, the terminal front, the gate. FF1 Pravoka and Coneria and Deltarune's Castle Town and Card Kingdom are strictly symmetrical, but those are single set pieces; the fabric around a node is asymmetrical (Pokemon Pallet, Viridian, Pewter, Vermilion are all asymmetrical).
- No more than 2 identical buildings adjacent (a mirrored pair is fine, a third must differ in size, roof or sign).
- Repeated structure needs a variable in every instance: roof palette, door column, chimney column, sign icon or flower box.

## B5. Edges

| Edge | Treatment | Width | Where seen |
| --- | --- | --- | --- |
| Land boundary | fence plus tree wall | fence 1, trees 2 to 3 deep | Pallet (fence ring), Viridian (trees), FRLG Vermilion (tree block 6 x 10) |
| Cliff | 1 tile dark edge plus a rock face; ledge opening only at stairs | 1 to 2 | Pewter, Mossdeep terraces, FRLG Vermilion beach edge |
| Quay | paving, coping row, wall face, water | 2 tiles from paving to water | Part C |
| Beach | sand strip, foam tile, water | 2 to 3 | FRLG Vermilion 2 to 3 tile sand |
| Rail terrace | white rail row with 3 wide stair gaps | 1 | Slateport |

There is no raw edge anywhere: every map boundary is a building wall, a fence, a tree wall of at least 2 deep, a cliff or water. Exits are the only gaps, 4 wide, with a sign or lamp pair.

## B6. Maximum runs and density bands

| Item | Maximum run | Break with |
| --- | --- | --- |
| Identical wall tiles | 4 | window, V variant, pilaster |
| Identical roof tiles | 6 | chimney, gable, roof palette change |
| Identical paving tiles | 8 | alternate stone, drain, mat, seam row |
| Fence, rail, bollard series | 8 | post, gap (2), gate, sign |
| Freestanding identical props (crate, barrel, bench, lamp, tree) | 2 in a row | a different prop or a 2 tile gap |
| Water without a feature | 10 tiles in any direction | boat, rock, post, foam tile |

Density by zone (building tiles as a share of the zone): open waterfront 0 to 10 percent, working quay 10 to 20, town core 20 to 30, fringe 5 to 12. Whole room 10 to 25. Props 8 to 20 pieces per screen. Nowhere is more than 10 tiles from a prop, a sign or a door (playbook rule 1 caps it at 8 for the critical path). Pokemon reference: building share 5.0 to 22.2 percent, median about 13; walkable 28.8 to 62.8 percent (Crosley). The FF6 cities (Nikeah, South Figaro) run 40 to 50 percent building and read as a maze for that reason: do not copy that density.

## B7. Tile adjacency grammar (what may touch what)

Adjacency is defined per edge, the way Townscaper and Wang tile sets do it (each tile has a type on each corner or side; two tiles may sit together only if the shared side types match). In practice, for an NES tile set:

| Tile class | May touch (sides) | Never touches directly |
| --- | --- | --- |
| Roof | roof (same building), ground or paving or tree on the north, wall on the south | water, door, sign |
| Wall, window | roof above, wall or pilaster beside, apron below | water, tree, fence |
| Door | wall on three sides, apron below | prop, tree, fence |
| Apron and paving | wall (south face), paving, coping, steps, pier root, props | roof, water |
| Coping and rail | paving to the land side, wall face to the water side, bollard, lamp, steps, pier root | wall of a building, tree |
| Quay wall face | coping above, water below, ladder tile, steps | building |
| Water | wall face, pier plank edge, rail, beach, rock, boat, water | paving, building, tree, fence |
| Pier plank | plank, coping (root only), rail, water | building |
| Tree | tree, ground, fence | paving (put one ground fringe tile between), water |
| Fence | ground, post, gate gap, building corner | water |
| Steps | coping (top), water (bottom), posts either side | wall |
| Props (crate, barrel, bench) | paving, apron, wall (against), each other up to 2 | door pad, steps, pier planks |

Use a generator (Wave Function Collapse) only to fill ground, paving variation and tree walls under these side rules. Landmarks, doors, signs, piers and exits are placed by hand or by the OSM step (Part D) and are fixed before the fill runs.

## B8. Landmarks, paths, framing, exits, rewards

- First screen: the arrival tile is at the top centre of a room entered from the north. The street axis runs down the centre; 2 to 3 buildings stand on each side; the tallest silhouette (terminal gable or tower) appears in the bottom third of the first 16 x 15 view; a signboard stands within 6 to 10 tiles; the first door is 10 to 17 tiles from the arrival tile; a band of water colour or the mast of the ship shows by the second screen.
- Landmarks: at least one per screen, 12 to 16 tiles apart along the route; the landmark sits at the END of a sight line, not beside it (playbook section 1.2).
- Path contrast: the route is the lightest large value; ground around it is darker; the accent hue is kept for doors, signs, steps and the gangway.
- Exits: 1 to 4 per room; each is 4 wide, flanked by a lamp pair, a fingerpost or a sign naming the destination.
- Dead ends: none on the critical path; a side dead end ends in a prop cluster with a reward (a chest behind the crate stack, a note on the steps) and a visible hint (a lamp or a 2 tile lane leading there). Vermilion in Red and Blue fences a 3 x 3 garden with a cuttable tree: a visible, gated secret.

## B9. Palette discipline

| Surface | Hue families | Notes |
| --- | --- | --- |
| Ground and paving | 1 family, 2 values (light route, darker verge) | route lighter than verge |
| Roofs | 2 colours per district, alternating | terraces A B A |
| Walls | 1 colour per district | windows are the warm lit tiles |
| Water | 1 family, 3 values (edge, mid, deep) plus a foam tile | animate 2 frames |
| Accent | 1 hue, reserved | doors, signs, steps, gangway, ticket windows |

References: Pokemon Gen 1 is 4 greys with shape doing all the work; FRLG/RSE use one hue per building class (red roof Center, blue roof Mart, orange houses) so the player reads function by colour; FF6 Nikeah puts cool blue slate roofs over warm timber and lit windows; Undertale Snowdin sets warm orange windows and interiors against a cold blue exterior so "go here" is the only warm thing; Deltarune Castle Town uses blue outlines and cyan icons on black. On the NES, assign one 2C02 background subpalette per role (water and quay, roofs, walls and ground, accent) so a 16 x 16 tile never needs more than its subpalette.

## B10. Prop vocabulary by district

| District | Props (count per screen) |
| --- | --- |
| Old town street | lamps 2, flower boxes 2 to 4, benches 1, signs 2, barrels 2, a tree pair |
| Plaza | centrepiece 1 (fountain, statue, flagpole, anchor), benches 2 to 4, lamps 4, trees 2 to 4 |
| Working quay | crates and containers in 2 clusters, barrels 3 to 5, bollards every 3rd tile, crane 1, lamps 2, a signboard |
| Pier | planks, rails, bollard pairs, lamp pair, ship or boat, a rope tile |
| Fringe | trees as a wall 2 to 3 deep, fences, hedges, a signpost |

---

# PART C. Harbour and quay grammar

## C1. The quay in cross section (read north to south, one column of tiles)

```
y0   W   building ground row (door row)
y1   :   apron (paving), 4 to 6 rows on a working quay, 2 to 3 at a doorstep
y2   :
y3   :
y4   :
y5   =   coping row: low rail, bollard every 3rd tile, lamp every 6 to 8, gaps for steps and pier
y6   #   quay wall face (dark, solid, with a ladder tile now and then)
y7   ~   water edge tile (foam)
y8   ~   water
y9   ~   water (deeper value)
```
From paving to open water is exactly 2 tiles of edge (coping and face). A beach shore replaces the coping and face with 2 to 3 tiles of sand and a foam tile.

## C2. Edge rules

- The straight quay run is at least 8 tiles; a shore run is never shorter than 4 (no 1 tile noise, which is what the traced OSM coast produced).
- Corners are right angles with a corner tile (outer and inner), the usual 3 tile edge set rotated four ways. A diagonal coast is a staircase of 2 by 2 steps.
- Inlets and slips are at least 5 wide and 4 deep; a boat slip 6 x 5 is a good size.
- Every opening in the coping is a purposeful thing: steps (3 wide), pier root (3 wide), gangway (2 wide), slipway (4 wide). Anything else is a wall.

## C3. Pier and jetty

3 wide planks for the boarding pier, 2 wide for a jetty, length 8 to 12 rows. Rail posts on both sides, bollard pairs every 3rd row, lamp pair at the head, a rope tile at the berth. Reference: FRLG Vermilion's boardwalk is 3 wide and about 15 long with a T head and a stone ramp with lamp pillars at the root; Red and Blue Vermilion ends in a ramp and a ring of bollards; Olivine's port is a dedicated screen: a T shaped plank pier (a 14 x 2 bar and a 1 wide stem, narrow because the player is grid locked) inside a ring of posts, leading to one ship and a sign "To the S.S. Aqua".

## C4. Boats at their moorings

- Alongside the quay: hull parallel to the face, 1 tile gap, painter line, ladder.
- Sizes: dinghy 3 x 2, fishing boat 6 x 3, ferry or ship 12 x 4 (ship_small should be the largest vessel in the room and sits at the main berth or the pier head).
- Order along a quay, left to right: steps with dinghies, fishing boat, pier, ship. At most 3 vessels per screen, never two of the same size adjacent.
- The ship is the destination of the pier: its gangway is on the pier axis.

## C5. Cargo and the working quay

Cargo clusters (A13) sit between the warehouse door and the crane, leaving a 2 tile lane; the crane (A11) stands at the quay edge with the jib over the berth; rails painted in the paving show its track. Barrels and crates beside shops and the pub belong to those buildings. A tarp pile or a rope coil is the cheapest way to break a run of crates.

## C6. Ferry terminal, ticket office, signs

The terminal (A5) faces the quay, its door on the pier axis; ticket windows flank the door; the dock office (A6) sits at the other end of the apron. Signboards (A20): FERRY at the terminal, TICKETS at the windows, DOCK OFFICE at A6, NO ENTRY across the cargo lane, and a fingerpost at the arrival junction. Words are 1 or 2 short lines; icons (anchor, ship) carry the meaning for a fast read.

## C7. How a real quay is simplified into a JRPG one

1. Keep the topology: the order of quay, road, terminal and old town, and where the water is.
2. Compress distance: 8 to 10 m per tile for streets; any empty stretch longer than 10 tiles collapses to 10.
3. Inflate small things: a 30 m building becomes a 4 x 4 cottage, not a 2 x 2.
4. Straighten: one straight quay face with at most 2 recesses; one pier; one berth.
5. Keep 3 to 5 landmarks from the real place (terminal, one old building, the pier, the ship); drop the rest to props.
6. Cluster the props; never scatter them.

---

# PART D. Turning OpenStreetMap data into a designed map

Principle: OSM supplies topology and positions; the style guide supplies shape. Keep the street graph, the landmark positions and the order of things along the shore. Replace every outline with a clean archetype, widen every street to its class width, regularise the shoreline, then place props by rule. The tracer that produced overview_before.png stopped after rasterising outlines; the steps below are what was missing.

## D1. Steps

1. Read and classify. Parse OSM nodes and ways. Keep: highway=* (centrelines), building=*, amenity, shop, man_made=pier, man_made=quay, man_made=crane, man_made=lighthouse, natural=coastline and water polygons, leisure=marina, barrier=fence|wall, highway=street_lamp, amenity=bench, natural=tree. Project to local metres.
2. Choose scale. Pick k metres per tile, 8 to 10 for streets. Fit the study area to the room (48 x 45 for Town Quay) by compressing empty gaps longer than 10 tiles to 10 (keep the order of landmarks). Buildings are NOT scaled by k: they take their archetype footprint.
3. Streets. Rasterise each highway centreline to a 4 connected path (right angle bends only, Manhattan snap, minimum straight run 6). Assign width by class: primary or secondary 4, residential 3, service, footway and alley 2. Merge junction nodes into 4 x 4 or 3 x 3 squares. Pull parallel streets onto a grid whose pitch is a multiple of 2. Dead ends longer than 4 get a turning square or are removed.
4. Blocks. The regions between streets are blocks. Fill each block by frontage: buildings sit with their bottom row against the street edge, doors facing the street or apron; the back is a 1 tile lane (fence or trees); leftover interior becomes a courtyard, trees or a market.
5. Assign archetypes (table D2) to each OSM building by tag first, then by area and aspect ratio.
6. Snap each footprint (D3).
7. Shoreline (D4).
8. Fixed landmarks. The terminal, dock office, pier, ship berth, crane and one old landmark are pinned at their OSM positions (after the compression of step 2) before any fill; the arrival axis is drawn to the main landmark.
9. Props by rule: lamps along coping and at doors, bollards along the quay, benches facing water, cargo near the warehouse and crane, trees as border walls, signs on door rows.
10. Fill and polish under the adjacency rules of B7 (WFC for ground and paving variation only).
11. Validate with the checklist of Part E and tools/map_audit.py; fix and loop.

## D2. Archetype assignment

| OSM tag or condition | Archetype |
| --- | --- |
| building=house, detached, residential, area 40 to 120 m2 | A1 cottage |
| building=terrace, or a run of 3 or more adjoining houses | A2 terrace (3 units per block) |
| shop=*, building=retail, amenity=cafe or restaurant | A3 shop |
| building=warehouse or industrial, area over 200 m2 | A4 warehouse (split if over 8 wide) |
| amenity=ferry_terminal, public_transport=station with ferry, building=transportation | A5 terminal |
| office=*, building=office near the quay, harbour master | A6 dock office |
| man_made=lighthouse or tower, building with height over 20 m | A7 tower |
| amenity=place_of_worship | A8 chapel |
| amenity=pub or bar | A9 pub |
| man_made=pier, harbour=yes landing | A10 pier or jetty |
| man_made=crane | A11 crane |
| leisure=marina, waterway=dock | water with A12 boats and A18 steps |
| any other building under 40 m2 | dropped |
| any other building over 120 m2 and under 200 | cottage pair or shop |

## D3. Footprint snapping

1. Compute the minimum rotated rectangle of the polygon; rotate to the nearest axis (0 or 90 degrees). If the rotation is under 20 degrees, snap to the street axis it faces.
2. Fill ratio = polygon area / rectangle area. At 0.85 or more: rectangle. Below that, if the missing area is one rectangle of at least 3 x 3 in a corner: L. Otherwise split into two rectangles with a 1 tile gap.
3. Round width and depth to the nearest allowed footprint of the assigned archetype (A1 4 x 4; A3 5 x 4; A4 8 x 5; A5 9 x 6; A6 5 x 4; A8 5 x 6; A9 6 x 4; A2 9 x 4), keeping area within plus or minus 30 percent; never exceed 9 wide.
4. Snap the south facing edge to the street edge; snap position to a 2 tile grid; if two buildings overlap, push the later one along the street axis; if the gap is 2, widen to 1 or 3 (gap rule B3).
5. Choose the door column by archetype (house column 2, public centred) and the sign on the door row.
6. Check the apron: 2 x 2 free tiles with a path to the nearest street; if not, move the building or delete it. Doors never face a wall, water or tree.

## D4. Shoreline regularisation

1. Rasterise the coastline and water polygons at the tile grid.
2. Morphological opening then closing with a 3 x 3 element, radius 1: removes features under 3 tiles.
3. Simplify with Douglas Peucker, epsilon 1.5 tiles, then snap segments to 0 or 90 degrees; merge collinear runs; delete any run under 4 tiles.
4. Force the working quay to one straight line; keep at most 2 recesses (slips), each at least 5 x 4.
5. Lay quay tiles: coping row on the land side, wall face on the water side, foam row; corners with edge tiles.
6. Cut openings only for steps (3), pier root (3), gangway (2), slipway (4).
7. Add the pier, boats and bollards from Part C.

## D5. What is kept and what is invented

| Kept from OSM | Invented by the guide |
| --- | --- |
| street graph and junction order | street widths and corner geometry |
| landmark positions (compressed) | building shapes, roofs, doors, signs |
| the order of buildings along the shore | the quay edge, steps, bollards |
| water to land proportion (roughly) | the pier, boats, cargo, props |
| names for signs | palette, symmetry at nodes |

---

# PART E. Review checklist: 15 yes or no questions for a render

Pass = every answer is YES. Apply to the full room render and to each 16 x 15 screen on the critical path.

1. Is every building a rectangle or an L with a visible roof, wall and door?
2. Is every building 9 tiles wide or less, or broken into units by a gap or roof change?
3. Does every door open onto a walkable 2 x 2 apron that connects to a street without crossing a prop?
4. Is every street at least 2 wide (alley), 3 or 4 on main routes, and the same width along its whole length?
5. Does every public building (shop, pub, terminal, office) have its door on its bottom row and a sign on that row 1 or 2 tiles right of the door (houses, warehouse, chapel and lighthouse need none)?
6. Does every screen show a focal point (a landmark, a node or a pier axis)?
7. Is a landmark visible from the arrival tile of the room, not hidden behind a taller roof?
8. Is every shore a straight run of 4 tiles or more with a quay edge, rail, beach or cliff, and are all openings in it purposeful (steps, pier, gangway)?
9. Is there no building tile touching a water tile?
10. Does a screen ever show more than 2 identical freestanding props in a row? (must be NO; fences, rails and bollard series stop at 8 with a post, gap or gate)
11. Is any run of identical wall, roof or paving tiles longer than 4, 6 and 8 respectively? (must be NO)
12. Does each district use 4 hue families or fewer plus a single reserved accent, and is the accent used only on usable things?
13. Is density banded (open waterfront, denser core, looser fringe) with building tiles between 10 and 25 percent of the room?
14. Does the main route read as the lightest large value, and is every exit 4 wide and flagged by a sign or a lamp pair?
15. Is every dead end either closed off by a boundary (fence, wall, trees) or ended in a prop cluster that holds a reward or a story beat?

---

# PART F. Six annotated comparisons (current Town Quay against the reference maps)

Each shows what the render does, what the references do, and the fix.

1. Building shapes. Now: brick slabs with sawtooth edges, 27 x 17 and 15 x 27 tiles, no roof, wall or door row. References: Pokemon RBY Vermilion has seven buildings, each 3.5 to 4 wide and 4 tall (roof 2, window row, door row), Gym 6 x 4; FRLG Vermilion 5 x 3 or 4 x 4 houses, 5 x 4 Center, 7 x 5 Gym; Slateport 4 x 4 Center and Mart, 7 x 6 Contest Hall, 8 x 7 shipyard. Fix: archetypes A1 to A9, rules 1 and 2 of Part 0, B3.
2. Streets. Now: the leftover grey cobble between slabs, 1 to 17 wide, with no edge or centrepiece. References: Slateport's boulevard is 3 wide with 3 wide cross streets and a 24 x 6 harbour forecourt; Goldenrod uses 2 to 3 wide pink boulevards between regular blocks; FF6 alleys are 2 wide. Fix: B2 widths, B4 blocks, junction squares.
3. Water edge. Now: brick butts straight into water in 2 to 6 tile steps along the south west coast. References: RBY Vermilion rings the water in a row of bollards one tile off the land; FRLG Vermilion has a dark 1 tile cliff edge over a 2 to 3 tile sand strip; Slateport has a white rail with 3 wide stair gaps and a paved terrace. Fix: Part C, B5, D4.
4. The pier. Now: a grey 6 x 8 block with rail fragments (quay_pier_before_after.png). References: FRLG Vermilion boardwalk 3 wide, 15 long, T head, lamp pillars flanking a stone ramp; Olivine port a T pier (14 x 2 bar, 1 wide stem) with a ring of posts and one ship at the end; FF5 Carwen a wooden jetty 2 to 3 wide with two branches. Fix: A10, A18, A21, C3.
5. Focal point and first screen. Now: no landmark; 20 identical lamp icons and 15 identical window icons are the only accents, spread evenly. References: Pewter and Vermilion put one coloured landmark per screen (red roof Center, brown roof Gym); Undertale Snowdin Town is a 136 x 12 tile strip with the shop, inn and Grillby's as a facade row, and a Christmas tree on the axis; Deltarune Castle Town is a central road with symmetric doors. Fix: B8, A5, A7, rule 6.
6. Props and accent logic. Now: props are single tokens, doors are red squares on brick edges that face brick or water. References: Nikeah's market yard is a cluster of 15 to 20 crates and barrels beside a quay line and a small flower bed; Slateport's market is 2 x 3 stalls with crates; Pokemon doors always face an apron and carry a sign on the same row. Fix: A13, A19, A20, C5, B9.

---

# PART G. Sources

Reference maps looked at (VGMaps Atlas index pages; files are public, studied locally, none stored in the repo):

- G1. Pokemon Red, Green (J) and Blue: Pallet Town, Viridian City, Pewter City, Lavender Town, Vermilion City (also Cerulean and Celadon downloaded). https://www.vgmaps.com/Atlas/GB-GBC/index.htm
- G2. Pokemon Gold and Silver: Olivine City (with its port screen) and Goldenrod City, maps by Daniel Chaviers. https://www.vgmaps.com/Atlas/GB-GBC/index.htm
- G3. Pokemon FireRed and LeafGreen: Vermilion City (also Pallet, Celadon, Saffron downloaded). https://www.vgmaps.com/Atlas/GBA/index.htm
- G4. Pokemon Ruby and Sapphire: Slateport City, Dewford Town, Mossdeep City (Lilycove downloaded). https://www.vgmaps.com/Atlas/GBA/index.htm
- G5. Final Fantasy I (NES: Pravoka, Coneria, Melmond, world), II/IV (SNES: Baron), V (Carwen, world), VI (Nikeah, South Figaro, world of Balance), world maps for VII to X. https://www.vgmaps.com/Atlas/NES/index.htm , https://www.vgmaps.com/Atlas/SuperNES/index.htm , https://www.vgmaps.com/Atlas/PSX/index.htm , https://www.vgmaps.com/Atlas/PS2/index.htm
- G6. Undertale: Snowdin region map. https://www.vgmaps.com/Atlas/PC/index.htm
- G6b. Deltarune location screenshots: Castle Town, Card Kingdom, Hometown. https://deltarune.wiki/wiki/Castle_Town , https://deltarune.wiki/wiki/Card_Kingdom , https://deltarune.wiki/wiki/Hometown

Research (G7, G8 and G10 were fetched and read this session; G11 to G16 are cited through the project playbook's summaries; G17 refused an automated fetch):

- G7. Blake Crosley, Pixel-Art Town Layout: Pallet to Pelican Town, Measured (2026): town sizes, building shares, door distances, sign placement. https://blakecrosley.com/blog/pixel-art-towns-on-iphone
- G8. Oskar Stalberg, how Townscaper works (tile adjacency by corner types on an irregular grid): https://www.gamedeveloper.com/game-platforms/how-townscaper-works-a-story-four-games-in-the-making ; Bad North and WFC dioramas: https://80.lv/articles/using-wave-function-collapse-algorithm-for-dioramas ; overview: https://en.wikipedia.org/wiki/Townscaper
- G9. Maxim Gumin, Wave Function Collapse: https://github.com/mxgmn/WaveFunctionCollapse
- G10. Kevin Lynch, The Image of the City (1960): paths, edges, districts, nodes, landmarks. https://en.wikipedia.org/wiki/The_Image_of_the_City
- G11. Christopher Totten, An Architectural Approach to Level Design (CRC Press, 3rd edition 2025). https://www.routledge.com/An-Architectural-Approach-to-Level-Design/Totten/p/book/9781003863205
- G12. Koichi Hayashida on kishotenketsu (Eurogamer, 2015): https://www.eurogamer.net/how-nintendos-best-mario-levels-were-structured-using-chinese-poetry
- G13. Dan Taylor, Ten Principles for Good Level Design (GDC 2013): https://www.gamedeveloper.com/design/video-the-ten-principles-for-better-level-design
- G14. Scott Rogers, Everything I Learned About Level Design I Learned From Disneyland (GDC 2009): https://www.gamedeveloper.com/design/video-everything-i-learned-about-level-design-i-learned-from-disneyland
- G15. Shigesato Itoi on Mother 2 (shmuplations): https://shmuplations.com/earthbound/ ; Toby Fox on Undertale: https://meloshantani.wordpress.com/2013/05/25/toby-foxs-undertale-dev-2-dev-interview-1/
- G16. Mark Brown, Boss Keys (Game Maker's Toolkit): https://youtube.com/watch?v=ouO1R6vFDBo
- G17. PokeCommunity fangame mapping tutorials (routes and cities): https://daily.pokecommunity.com/2017/09/14/fangame-tutorials-mapping-routes/ (cited through the playbook; the site refused an automated fetch this session)
- G18. OpenStreetMap tag wiki: https://wiki.openstreetmap.org/wiki/Key:building ; data licence ODbL: https://www.openstreetmap.org/copyright
- G19. Project documents read in full: LEVEL-DESIGN-PLAYBOOK.md (24 sources, section 4 tool rules), MAP-AUDIT.md (Town Quay storm room score 1561, 230 unreachable tiles, 77 pinch tiles, longest walk 51), JRPG-LESSONS.md.

Procedural city and grammar background (known work, not fetched this session): Parish and Mueller, Procedural Modeling of Cities (SIGGRAPH 2001), https://dl.acm.org/doi/10.1145/383259.383292 ; Wonka et al., Instant Architecture (SIGGRAPH 2003), https://dl.acm.org/doi/10.1145/882262.882324 .


---

# APPENDIX A. Worked example: Town Quay redrawn by these rules (48 x 45 tiles = 3 x 3 screens)

A schematic, one glyph per tile, generated by a script from the archetypes of Part A, so every building is exactly the diagram in Part A. North is up; the player arrives at the top centre (x 22 to 25, y 0) and the water is south. Glyphs follow the legend of Part A (* is the plaza centrepiece, U the crane hook). It is a layout target for the tile art and for the OSM pass, not final art: every roof, wall, door, rail and bollard glyph becomes one 16 by 16 tile.

```
    000000000011111111112222222222333333333344444444
    012345678901234567890123456789012345678901234567
00  TTTTTTTTTTTTTTTTTTTTTT::::TTTTTTTTTTTTTTTTTTTTTT
01  TTTTTTTTTTTTTTTTTTTTTT::::TTTTTTTTTTTTTTTTTTTTTT
02  TTTTTTTTTTTTTTTTTTTTTL::::L^^+^^TTTTTTTTTTTTTTTT
03  TTTTTTTTTTTTTTTTTTTTT.::::.rrrrrTTTTTTTTTTTTTTTT
04  TT.^C^^f^C^^f^^^^^TTT.::::.PWGWPTTTT^C^^f^C^^TTT
05  TT.rrrrfrrrrfrrSrrTTT.::::.PwWwPTTTTrrrrfrrrrTTT
06  TT.wWWwfwWWwfAAAAATTT.::::.PwWwPTTTTwWWwfwWWwTTT
07  TT.WDWWfWDWWfwwDSwTTTS::::SPWDWPTTTTWDWWfWDWWTTT
08  TT.::::::::::::::::::::::::::::::::::::::::::.TT
09  TT.::::::::::::::::::::::::::::::::::::::::::.TT
10  TT.::::::::::::::::::::::::::::::::::::::::::.TT
11  f^^C^^C^^^f^C^^::::^^^^^^^^^::::^C^^C^f^^^^^.TTT
12  frrrrrrrrrfrrrr::::rrrGGGrrr::::rrrrrrfrrSrr.TTT
13  fWwWWwWWwWfwWWw::::PwwSSSwwP::::WwWWwWfAAAAA.TTT
14  fWDWWDWWDWfWDWW::::PwwWWWwwP::::wwDSWwfwwDSw.TTT
15  ..:::::::::::::::::PAAAAAAAP::::hh::OO::::::.TTT
16  .L::::L:::::::L::::PWtDDDtSP:::::::::::::::L.TLT
17  ::::::::::::::::::::::::::::::::::::::::::::::::
18  ::::::::::::::::::::::::::::::::::::::::::::::::
19  ::::::::::::::::::::::::::::::::::::::::::::::::
20  ::::::::::::::::::::::::::::::::::::::::::::::::
21  TL=L=::::::::::::::SS:::::::::::::^^^^^^^^:::.LT
22  TT^^^::AAA:AAA:::TT:::::::::^^C^^:rrrrrrrr:::.TT
23  TTWwW::vvv:vvv:::TT:::::::::rrrrr:PwwVVwwP:::.TT
24  TTkkk:::O:::O:::::::::::::::wWwWw:PWWVVWWP:::.TT
25  TTWwW::::::::::::::::::**:::WWDSW:PWWDDWWP:::.TT
26  TTkkk::AAA:AAA:::::::::**::::::::::::::::::::.TT
27  TTWWW::vvv:vvv:::::::::::::::::::::::::UJJJM:.TT
28  TTWDW:::O:::O::::::::::::::::::XXX:oo::::::M:.TT
29  TT.::::::::::::::::::::::::::::XXX:oo::::::KK.TT
30  TT.::::::::::::hh:::L:::::Lhh:::OO:o:::::::KK.TT
31  =b===b:::b===L==b=====ppp===b==L==b::b==b==b==b=
32  ######sss############|ppp|#########gg###########
33  ~~~~~~sss~~~~~~~~~~~~bpppb~~~~~~~~~gg~~~~~~~~~~~
34  ~dod~~sss~dod~~~m~~~~|ppp|~~~NN~cccgg~~~~~~~~~~~
35  ~HH>~~~~~~HH>~~cdddd~|ppp|~dddddddddddd~~~~~~~~~
36  ~~~~~~~~~~~~~~HHHHH>~bpppb~HHHHHHHHHHH>~~~~~~~~~
37  ~~~~~~~~~~~~~~~~~~~~~|ppp|~~~~~~~~~~~~~~~~~~~~~~
38  ~~~~~~~~~~~~~~~~~~~~~|ppp|~~~~~~~~~~~~~~~~~~~~~~
39  ~~~~~~~~~~~~~~~~~~~~~LpppL~~~~~~~~~~~~~~~~~~~~~~
40  ~~~~~~~~~~~~~~~~~~~~~=====~~~~~~~~~~~~~~~~~~~~~~
41  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
42  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
43  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
44  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
```

How it meets the rules (numbers measured on the diagram above by a script):

- Zones from the north: tree band (y 0 to 3), row B of buildings (doors on y 7), north lane 3 wide (y 8 to 10), row A of buildings (doors on y 14; the ferry terminal 9 x 6 stands on the arrival axis with its doors on y 16), quay road 4 wide (y 17 to 20, exits at both ends, x 0 and x 47, flanked by lamp pairs), working forecourt (y 21 to 30), then coping (y 31), wall face (y 32) and water. This is the banding of B6: dense core at the top, open waterfront at the bottom.
- First screen (y 0 to 14, arrival at x 22 to 25): a street 4 wide, the shop and the chapel in row B on either side, the pub and the terminal gable (y 12) at the bottom of the view, at the END of the arrival axis; the street jogs round the terminal by the 4 wide alleys at x 15 to 18 and x 28 to 31. The first door reached on foot (tile x 29, y 7) is 15 steps from the arrival tile (Pokemon range 10 to 17).
- Axis: terminal doors (x 22 to 24, y 16), forecourt centrepiece (x 23 to 24, y 25 to 26), pier root (x 22 to 24, y 31), lamp pair at the pier head (y 39): one straight 23 tile line, symmetric at the nodes only; every other building is asymmetric. The pier head is 49 steps from the arrival tile.
- Streets: arrival street 4, quay road 4, north lane 3, alleys 4, door aprons 2 deep; nothing narrower than 3. All 19 door tiles are reachable (0 unreachable) and 0 lack 2 free tiles below. Unreachable walkable tiles: 0.
- Buildings: widths 3 to 9 (lighthouse 3, cottages 4, shops and chapel 5, pub 6, warehouse 8, terrace and terminal 9), none wider than 9; gaps between neighbours are 0 (terrace units), 1 (a fence) or 4 (alleys); every building has a roof, a wall and a door on its bottom row, and cottage doors are off centre.
- Shore: one straight quay run of 48 tiles with 2 tiles of edge (coping y 31, face y 32), a bollard every 3rd tile, lamps at x 13 and x 31, and only 3 openings with a purpose (steps x 6 to 8, pier x 22 to 24, gangway x 35 to 36). Vessels: a 12 x 4 ship at the berth east of the pier, a 6 x 3 fishing boat and two 3 x 2 dinghies west of it.
- Cargo and landmarks: a 7 x 3 cargo cluster and a crane within 8 tiles of the warehouse door; a market of 4 stalls 1 tile apart in the west; the lighthouse (3 x 8) as the second landmark at the west end; the terminal gable as the first.
- Edges: trees 2 to 4 deep on the north, west and east with one bare ground tile between trees and any paving; a fence where a building row ends; no raw edge.

Measured on the diagram: building tiles 16.1 percent of the room, water 21.9 percent, walkable (ground, paving, planks, steps, gangway) 37.2 percent of the room and 47.7 percent of the dry land, against the targets in Part 0 rule 7 and B6 (building 10 to 25 percent, walkable 35 to 60 percent). Overlap warnings from the script: 0. The Part E checklist, answered by inspection of this diagram: questions 1 to 11, 13 and 15 are YES; 12 and 14 concern hue and value, which only the tile art can settle.

---

# APPENDIX B. Reference measurements at a glance

| Map | Size (cells or tiles) | Screens | Typical footprints (W x H) | Door, street, shore numbers |
| --- | --- | --- | --- | --- |
| RBY Pallet | 20 x 18 | 2 x 2 | house 4 x 3, lab 6 x 4 | 3 doors, 1 exit, fence ring, 13 percent building (Crosley) |
| RBY Viridian | 41 x 35 | 4 x 4 | Gym 6 x 4, Mart and Center 4 x 4, huts 3 x 2 | lanes 3 to 4, tree walls 3 to 10 deep, 5 percent building |
| RBY Pewter | 40 x 38 | 4 x 4 | Museum 8 x 6, Gym 6 x 4, huts 3 x 2 | cliff 2 to 3 wide, fenced garden 6 x 4 |
| RBY Lavender | 20 x 18 | 2 x 2 | Center and Mart 4 x 4, huts 3 x 2, tower 5 x 8+ | 22 percent building |
| RBY Vermilion | 42 x 35 | 4 x 4 | houses 4 x 4 on a 4 cell pitch, Gym 6 x 4 | dock 2 wide x 14, ramp 2 x 10, bollard ring 1 off land |
| GSC Olivine | 40 x 28 + port 24 x 24 | 4 x 3 + 1 | houses 3 to 4 x 3, lighthouse 4 x 13 | port pier bar 14 x 2, stem 1 x 7, one ship |
| GSC Goldenrod | 40 x 44 | 4 x 5 | blocks 4 to 5 x 3 on 2 to 3 lanes | boulevard 3, 12 doors plus 45 doorless houses |
| FRLG Vermilion | 48 x 40 | 3.2 x 4 | houses 5 x 3.5 or 4 x 4, Center 5 x 4, Gym 7 x 5 | boardwalk 3 x 16, ramp 3 x 6, sand strip 2 to 3, route 5 wide |
| RSE Slateport | 40 x 60 | 2.7 x 6 | Center 4 x 4, Contest Hall 7 x 6, Shipyard 8 x 7 | boulevard 3 to 4, plaza 18 x 7, market 6 stalls, 10 percent building |
| RSE Dewford | 20 x 20 | 1.3 x 2 | houses 4 x 3, Gym 6 x 4 | pier 3 x 3, tree ring |
| RSE Mossdeep, Lilycove | 80 x 40 each | 5.3 x 4 | 4 x 3 houses, large halls 12 x 8 | terraces separated by 2 tile cliffs, 11 percent building (Lilycove) |
| FF1 Pravoka | 41 x 35 | 2.6 x 2.3 | houses 4 to 5 x 3, about 24 | wall 1, canal 1 to 2, road 3, plaza 7 x 7 |
| FF1 Coneria | 32 x 24 | 2 x 1.6 | houses 4 to 5 x 3, 9 | paths 1 to 2, river, one gate |
| FF4 Baron | 34 x 34 | 2.1 x 2.4 | 4 x 3 to 4 | lanes 3, 2 fountain basins |
| FF5 Carwen | 43 x 48 | 2.7 x 3.4 | roofs 4 to 6 x 4 to 5 | jetty 20 x 2 to 3, two branches |
| FF6 Nikeah | 30 x 62 | 1.9 x 4.4 | houses 6 to 8 x 6 to 8 | lanes 2, yard 15 to 20 crates |
| FF6 South Figaro | 55 x 55 | 3.4 x 3.9 | same kit | lanes 2, 40 to 50 percent building |
| Undertale Snowdin Town | 136 x 12 (20 px tiles) | 8.5 x 1 | facades 4.5 x 3.5, Grillby's 6 wide | street 5 to 6 tall, hedge 2 |
| EarthBound Summers | about 224 x 80 | 14 x 5.7 | hotels 6 to 10 x 5 to 6 | 4 parallel bands, promenade 2 to 3 |

# APPENDIX C. Lessons added after the second look

- Pier width: the Gen 1 and Gen 2 piers are 1 to 2 cells wide because the player is grid locked (Red and Blue Vermilion 2, Olivine stem 1). A free moving player needs 3 planks (jetty 2). Rule 5 and A10 stand.
- Slateport shipyard: a big shed 8 x 7 with a plain 1 tile double door, 2 timber gantry frames 2 x 2, 3 beached hulls 3 x 2, a white post and rail line, a brown cliff edge, foam; the harbour plaza is a terrace (rail, step, lawn, statue, 2 wide stair to the sand). Reuse as A4, A11, A18 and the plaza of B2.
- EarthBound Summers: bands in parallel (facade, promenade, beach, sea) and "one trim colour, many wall colours" make a long map legible.
- Townscaper (source G8): build in two passes, first the structure from tiles whose sides must match, then a separate decoration pass (windows, chimneys, benches, bushes, walls); rare high priority structures are placed first; large forms stay predictable while small details vary; long thin structures fail most often, so never make a 1 tile wide long piece (piers are 3 wide, alleys 2).
- Lynch (source G10) as a checklist for a quay: paths (the road and pier), edges (the quay face and the tree wall), districts (old town, working quay), nodes (forecourt, pier head, junction), landmarks (terminal gable, lighthouse, chapel).
- Additional images looked at after version 1 of this guide: Slateport south east crop and Olivine port screen at 2x (G2, G4), Lilycove (G4), EarthBound Summers (https://www.vgmaps.com/Atlas/SuperNES/index.htm), FF7 and FF8 pre-rendered port towns (https://www.vgmaps.com/Atlas/PSX/index.htm).
