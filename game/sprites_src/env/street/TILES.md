# STREET TILES: the tile table the map wiring reads

Drawn by `tools/art/make_style_b_places.py` for card ART-B-MAPS (t_d0566ebc). Do not edit by hand: rerun the tool.

The sheet is `street_tiles.png`, 128 by 96, 48 cells of 16 x 16, 42 tiles used, cut from the place itself so the tiles cannot drift from the frame they came from.

Map: `southampton_high_street`, 16 x 30 tiles, room palette `street_rain`.

## Colours are roles, not hex

| role | 2C02 entry | hex | why that entry |
|---|---|---|---|
| `grey_4` | $00 | #7c7c7c | $00 #7c7c7c, the one neutral mid grey in the 2C02: plaster in shade and wet stone |
| `blood_3` | $07 | #881400 | $07 #881400, the dark brick face and iron after dark |
| `stone_2` | $08 | #503000 | $08 #503000, the brown one step under brick: mortar, joints, dark wood |
| `sea_1` | $0C | #004058 | $0C #004058, the darkest cool output: joints, shadow, deep water |
| `ink` | $0F | #000000 | the canonical black $0F, the shared backdrop of every area |
| `grey_5` | $10 | #bcbcbc | $10 #bcbcbc, the lighter neutral: lit plaster and a wet slab's sheen |
| `blood_4` | $17 | #e45c10 | $17 #e45c10, the brick face under the lamp and painted rail |
| `gold_2` | $18 | #ac7c00 | $18 #ac7c00, the olive gold of a board in the middle of its ramp |
| `sea_2` | $1C | #008888 | $1C #008888, the harbour's mid swell |
| `paper` | $20 | #f8f8f8 | $20 #f8f8f8, the white of a mullion, lane paint and a shirt |
| `sea_3` | $21 | #3cbcfc | $21 #3cbcfc, azure: the shaded sky in a window |
| `gold_4` | $28 | #f8b800 | $28 #f8b800, pale gold: a lit board and lamp glass |
| `grey_3` | $2D | #787878 | $2D #787878, the darker neutral the road's tarmac spends |
| `sea_4` | $31 | #a4e4fc | $31 #a4e4fc, pale azure: the lit sky in a window |
| `gold_5` | $38 | #f8d878 | $38 #f8d878, the hot core of a window and lit lettering |

## The four background palettes

| palette | roles (dark, mid, light) | 2C02 entries | what it draws |
|---|---|---|---|
| `bg0_street_stone` | `sea_1`, `grey_4`, `grey_5` | $00, $10, $0C | wet paving and the kerb, with the puddles in the same cool ramp |
| `bg1_street_brick` | `stone_2`, `blood_3`, `blood_4` | $07, $08, $17 | the brick frontage, its mortar, doors and the wood of a shop front |
| `bg2_street_glass` | `sea_3`, `sea_4`, `paper` | $21, $31, $20 | shop windows and the sky above the roofline |
| `bg3_street_road` | `grey_3`, `grey_5`, `paper` | $2D, $10, $20 | the road: tarmac, wet kerb sheen and lane paint in paper |

A tile draws from exactly one palette, so no 16x16 area can carry a fourth colour besides the backdrop. The cut refuses a cell that breaks that, so the rule is a build error and not a review note.

## The room palette set

- **street_rain** (13 roles, cap 16): `ink`, `paper`, `dim`, `text`, `grey_3`, `grey_4`, `grey_5`, `sea_1`, `blood_3`, `blood_4`, `stone_2`, `sea_3`, `sea_4`

## The tiles

| # | name | char | palette | roles | first cell | blob test |
|---|---|---|---|---|---|---|
| 0 | `street_00` | `0` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 0,0 | light 45%, 10 rows no dark, 7 runs, 43 inner dark |
| 1 | `street_01` | `1` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 1,0 | light 62%, 12 rows no dark, 4 runs, 42 inner dark |
| 2 | `street_02` | `2` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 2,0 | light 63%, 12 rows no dark, 5 runs, 40 inner dark |
| 3 | `street_03` | `3` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 3,0 | light 44%, 10 rows no dark, 6 runs, 44 inner dark |
| 4 | `street_04` | `4` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 4,0 | light 7%, 0 rows no dark, 16 runs, 0 inner dark |
| 5 | `street_05` | `5` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 5,0 | light 19%, 15 rows no dark, 1 runs, 0 inner dark |
| 6 | `street_06` | `6` | `bg3_street_road` | `grey_3` `grey_5` `paper` | 6,0 | light 14%, 0 rows no dark, 16 runs, 14 inner dark |
| 7 | `street_07` | `7` | `bg3_street_road` | `grey_5` `paper` | 7,0 | light 14%, 16 rows no dark, 0 runs, 0 inner dark |
| 8 | `street_08` | `8` | `bg3_street_road` | `grey_5` `paper` | 8,0 | light 13%, 16 rows no dark, 0 runs, 0 inner dark |
| 9 | `street_09` | `9` | `bg3_street_road` | `grey_3` `grey_5` `paper` | 9,0 | light 14%, 0 rows no dark, 16 runs, 14 inner dark |
| 10 | `street_10` | `a` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 10,0 | light 19%, 15 rows no dark, 1 runs, 0 inner dark |
| 11 | `street_11` | `b` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 11,0 | light 7%, 0 rows no dark, 16 runs, 0 inner dark |
| 12 | `street_12` | `c` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 0,1 | light 26%, 8 rows no dark, 8 runs, 44 inner dark |
| 13 | `street_13` | `d` | `bg2_street_glass` | `paper` `sea_4` | 1,1 | light 60%, 16 rows no dark, 0 runs, 0 inner dark |
| 14 | `street_14` | `e` | `bg2_street_glass` | `paper` `sea_4` | 2,1 | light 30%, 16 rows no dark, 0 runs, 0 inner dark |
| 15 | `street_15` | `f` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 3,1 | light 44%, 9 rows no dark, 8 runs, 43 inner dark |
| 16 | `street_16` | `g` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 5,1 | light 23%, 7 rows no dark, 14 runs, 74 inner dark |
| 17 | `street_17` | `h` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 12,1 | light 45%, 9 rows no dark, 7 runs, 44 inner dark |
| 18 | `street_18` | `i` | `bg2_street_glass` | `paper` `sea_4` | 13,1 | light 29%, 16 rows no dark, 0 runs, 0 inner dark |
| 19 | `street_19` | `j` | `bg2_street_glass` | `paper` `sea_4` | 14,1 | light 61%, 16 rows no dark, 0 runs, 0 inner dark |
| 20 | `street_20` | `k` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 15,1 | light 25%, 8 rows no dark, 9 runs, 43 inner dark |
| 21 | `street_21` | `l` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 0,2 | light 26%, 8 rows no dark, 8 runs, 44 inner dark |
| 22 | `street_22` | `m` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 3,2 | light 43%, 2 rows no dark, 26 runs, 39 inner dark |
| 23 | `street_23` | `n` | `bg3_street_road` | `grey_3` `grey_5` `paper` | 6,2 | light 18%, 0 rows no dark, 18 runs, 75 inner dark |
| 24 | `street_24` | `o` | `bg0_street_stone` | `grey_5` | 7,2 | light 100%, 16 rows no dark, 0 runs, 0 inner dark |
| 25 | `street_25` | `p` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 12,2 | light 43%, 2 rows no dark, 27 runs, 40 inner dark |
| 26 | `street_26` | `q` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 15,2 | light 25%, 8 rows no dark, 9 runs, 43 inner dark |
| 27 | `street_27` | `r` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 1,3 | light 52%, 5 rows no dark, 19 runs, 24 inner dark |
| 28 | `street_28` | `s` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 2,3 | light 52%, 5 rows no dark, 19 runs, 24 inner dark |
| 29 | `street_29` | `t` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 3,3 | light 44%, 2 rows no dark, 26 runs, 39 inner dark |
| 30 | `street_30` | `u` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 4,3 | light 7%, 0 rows no dark, 20 runs, 4 inner dark |
| 31 | `street_31` | `v` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 12,3 | light 43%, 2 rows no dark, 27 runs, 40 inner dark |
| 32 | `street_32` | `w` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 1,4 | light 14%, 4 rows no dark, 14 runs, 137 inner dark |
| 33 | `street_33` | `x` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 2,4 | light 14%, 4 rows no dark, 13 runs, 139 inner dark |
| 34 | `street_34` | `y` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 3,4 | light 38%, 10 rows no dark, 7 runs, 43 inner dark |
| 35 | `street_35` | `z` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 4,4 | light 24%, 0 rows no dark, 28 runs, 37 inner dark |
| 36 | `street_36` | `A` | `bg0_street_stone` | `grey_4` `grey_5` `sea_1` | 11,4 | light 24%, 0 rows no dark, 28 runs, 37 inner dark |
| 37 | `street_37` | `B` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 12,4 | light 39%, 10 rows no dark, 6 runs, 44 inner dark |
| 38 | `street_38` | `C` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 1,5 | light 26%, 8 rows no dark, 8 runs, 44 inner dark |
| 39 | `street_39` | `D` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 2,5 | light 26%, 8 rows no dark, 8 runs, 44 inner dark |
| 40 | `street_40` | `E` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 1,6 | light 44%, 10 rows no dark, 6 runs, 42 inner dark |
| 41 | `street_41` | `F` | `bg1_street_brick` | `blood_3` `blood_4` `stone_2` | 2,6 | light 44%, 10 rows no dark, 7 runs, 40 inner dark |

## What was measured on the frame

| measure | value |
|---|---|
| distinct_colours | 10 |
| orphan_pixels | 0 |
| dither_patches | 0 |
| light_direction_correct | 14464 |
| light_direction_wrong | 3753 |
| light_direction_ratio | 3.85 |
| palette_groups_spent | 4 |

## How to wire it

1. A tile's index i sits `floor(i / 8)` rows down and `i % 8` cells across the sheet.
2. Give each 16x16 area the palette the tile's own `palette` names, and no other.
3. The map's characters are the ones in this table; `tile_legend` names each one.
4. A sheet has to reach the build through `tools/sync_art.py` and the art manifest before the game can draw it. This card writes the sheet and the table; PP-SCENES-WIRE (t_a192fcc8) owns the wiring.

