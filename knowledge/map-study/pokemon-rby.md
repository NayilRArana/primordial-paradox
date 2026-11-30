# Pokemon Red and Blue (Game Boy, 1996): towns

Files: D:\Temp\ref_maps\pokemon-rby\*.png (VGMaps "Unmarked" versions). Looked at: Pallet, Lavender, Viridian, Pewter at 1x with a grid, Vermilion at 2x with a grid. Cerulean (640x576) and Celadon (800x672) were downloaded but not examined.

## Grid and screen
- Walk cell 16 px (2 x 2 hardware tiles of 8 px). Screen 160 x 144 px = 10 x 9 cells. Player sprite 16 x 16 = 1 cell, grid locked; 4 cells left and 5 right of the player are visible.
- Sizes (image px / 16): Pallet 20 x 18, Lavender 20 x 18 (2 x 2 screens each), Viridian 41 x 35, Pewter 40 x 38, Cerulean 40 x 36, Vermilion 42 x 35, Celadon 50 x 42 (about 4 x 4 screens).
- Crosley (walkable share, building share): Pallet 60.6 and 13.3 percent, Viridian 53.6 and 5.0, Pewter 60.6 and 10.0, Cerulean 55.1 and 11.4, Lavender 48.1 and 22.2. First door from entry 10 to 16 cells; Pallet 10, median 12, max 17.

## Player against building
- Player 1 x 1. House 4 wide x 3 to 4 tall; Poke Center and Mart about 4 x 4 (3.5 wide of art on a 4 cell pitch); Gym 6 x 4; Pewter Museum about 8 x 6 with a 5 x 4 annex; Oak's Lab 6 x 4; huts 3 x 2. A house is 4 players wide and 4 tall.

## Building shape grammar
- A building is a rectangle. Rows from the top: roof 2 cells (hatched pattern, 1 px highlight on top and a dark right edge), a wall band with a continuous row of small windows (about 7 window dots across 4 cells), then the door row at the bottom: 1 cell door, left of centre on houses (cell 1 of 4), centred on the Gym.
- Public buildings carry their name on the wall, right of the door: POKe on the Center, MART on the Mart, GYM across the Gym's windows. Signs on posts (a 1 cell board) stand 1 to 2 cells beside every door on the same row (35 of 35 Center and Mart signs, Crosley).
- Gym has hip wings (roof pieces at both ends), the only roof variation besides the 3 x 2 hut (single roof row plus door row).
- Doorless filler exists: Vermilion's third top row building has no door.

## Streets, plazas, spacing
- No paved street tiles: the "street" is the pale ground between buildings. Open lanes are 3 to 6 cells (Vermilion's central space 5 cells tall, the lane between the lower rows 2 cells). Viridian N S road 3 to 4 cells.
- Buildings sit on a 4 cell pitch in rows: Vermilion top row at x 8, 12, 16 touching (party walls), then a 2 cell lane, then the fourth at 22.5. Rows are separated by 5 and 2 cell lanes.
- No plazas; the open ground itself is the plaza. Landmarks: Pewter Museum (largest roof), Lavender Tower (tall, top right), Vermilion Gym.

## Symmetry and repetition
- Asymmetrical everywhere; repetition is the same 4 x 4 house with a different sign. Fences run 12 to 18 cells (Vermilion y 4 and y 14) and always carry a sign or end at a building.

## Water, edges and piers
- Water is a dense diagonal hatch (animated). Vermilion: a ring of 1 cell white bollards one cell off the land, left column x 3 from y 5 to 31 and bottom row y 31 from x 3 to 38. The land edge is a 1 cell dark ledge line in steps 3 to 6 cells long (not noise).
- The dock: a 2 cell wide plank walk, 14 cells long (x 20 to 34, y 26 to 28), a 2 cell wide ramp 10 long (x 32 to 34, y 16 to 26) from town, and a 2 wide stem south to the ship. Pallet closes its edge with a fence ring and a 4 x 4 pond at the lower left. Viridian closes with tree walls 3 to 10 deep.

## Props
- Signs, fences, bollards, flower patches (4 x 2), tree clusters (2 x 2 each, as walls), ledges, a pond 6 x 3 (Viridian), a fenced 3 x 3 garden with one cuttable tree (Vermilion secret), a statue on the Gym lawn.

## Palette
- 4 grey values. Shape does all the work: roof dark hatch, wall mid grey, ground white with dots, water dense hatch, bollards white. No colour is needed to read function.

## Density and bands
- Building share 5 to 22 percent; the rest is open ground, trees, water. Pallet: 3 buildings in 360 cells.

## Paths and the first screen
- No path tile; fences and building rows draw the route. Pallet: leaving the house shows 3 doors at once, one exit (north gap 2 wide). Vermilion: arrival from the north with the Center (the first door in 6 of 7 Gen 1 and 2 towns) in view.

## Exits and signposting
- 1 to 4 exits per town, 2 cells wide, with a town or route sign near the gap.

## Rewards and secrets
- The fenced garden with the cuttable tree (visible, gated); hidden items; Route 1 is built to be backtracked.

## Takeaways for Town Quay
- Every building is a clean rectangle with 2 roof rows, a window band and a door row, 4 x 4 by default.
- Signs sit on the door row.
- The edge of the water is a row of posts, not raw land.
- Open lanes of 3 to 6 are enough; no street needs a texture to read as a street.
