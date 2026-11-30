# HALLS TILES: the tile table the map wiring reads

Drawn by `tools/art/make_style_b_places.py` for card ART-B-MAPS (t_d0566ebc). Do not edit by hand: rerun the tool.

The sheet is `halls_tiles.png`, 128 by 192, 96 cells of 16 x 16, 91 tiles used, cut from the place itself so the tiles cannot drift from the frame they came from.

Map: `wessex_lane_montefiore`, 16 x 15 tiles, room palette `halls_day`.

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
| `bg0_hall_wall` | `grey_4`, `grey_5`, `paper` | $00, $10, $20 | cold plaster, the dado rail, the skirting and the door: one grey ramp, lit from the top left |
| `bg1_hall_glass` | `sea_3`, `sea_4`, `paper` | $21, $31, $20 | the window: the frame in paper, the lit sky in pale azure, the shaded sky in azure |
| `bg2_hall_floor` | `stone_2`, `gold_2`, `gold_4` | $08, $18, $28 | the boards, the rug, the cartons and the chair: one warm ramp so the floor spends one group |

A tile draws from exactly one palette, so no 16x16 area can carry a fourth colour besides the backdrop. The cut refuses a cell that breaks that, so the rule is a build error and not a review note.

## The room palette set

- **halls_day** (11 roles, cap 16): `ink`, `paper`, `dim`, `text`, `grey_4`, `grey_5`, `sea_3`, `sea_4`, `gold_2`, `gold_4`, `stone_2`

## The tiles

| # | name | char | palette | roles | first cell | blob test |
|---|---|---|---|---|---|---|
| 0 | `halls_00` | `0` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 0,0 | light 19%, 15 rows no dark, 1 runs, 14 inner dark |
| 1 | `halls_01` | `1` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 0,1 | light 6%, 14 rows no dark, 2 runs, 1 inner dark |
| 2 | `halls_02` | `2` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 6,1 | light 47%, 2 rows no dark, 30 runs, 40 inner dark |
| 3 | `halls_03` | `3` | `bg0_hall_wall` | `paper` | 1,2 | light 100%, 16 rows no dark, 0 runs, 0 inner dark |
| 4 | `halls_04` | `4` | `bg1_hall_glass` | `paper` `sea_4` | 2,2 | light 25%, 16 rows no dark, 0 runs, 0 inner dark |
| 5 | `halls_05` | `5` | `bg1_hall_glass` | `paper` `sea_4` | 3,2 | light 34%, 16 rows no dark, 0 runs, 0 inner dark |
| 6 | `halls_06` | `6` | `bg1_hall_glass` | `paper` `sea_3` `sea_4` | 5,2 | light 25%, 4 rows no dark, 12 runs, 22 inner dark |
| 7 | `halls_07` | `7` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 6,2 | light 12%, 9 rows no dark, 7 runs, 8 inner dark |
| 8 | `halls_08` | `8` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 7,2 | light 38%, 14 rows no dark, 2 runs, 15 inner dark |
| 9 | `halls_09` | `9` | `bg1_hall_glass` | `paper` `sea_4` | 1,3 | light 25%, 16 rows no dark, 0 runs, 0 inner dark |
| 10 | `halls_10` | `a` | `bg1_hall_glass` | `sea_4` | 2,3 | light 100%, 16 rows no dark, 0 runs, 0 inner dark |
| 11 | `halls_11` | `b` | `bg1_hall_glass` | `paper` `sea_4` | 3,3 | light 12%, 16 rows no dark, 0 runs, 0 inner dark |
| 12 | `halls_12` | `c` | `bg1_hall_glass` | `sea_3` `sea_4` | 5,3 | light 88%, 0 rows no dark, 16 runs, 28 inner dark |
| 13 | `halls_13` | `d` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 6,3 | light 23%, 0 rows no dark, 17 runs, 15 inner dark |
| 14 | `halls_14` | `e` | `bg0_hall_wall` | `grey_4` `grey_5` | 7,3 | light 56%, 0 rows no dark, 16 runs, 75 inner dark |
| 15 | `halls_15` | `f` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 8,3 | light 25%, 11 rows no dark, 5 runs, 48 inner dark |
| 16 | `halls_16` | `g` | `bg0_hall_wall` | `grey_4` `grey_5` | 9,3 | light 56%, 0 rows no dark, 16 runs, 75 inner dark |
| 17 | `halls_17` | `h` | `bg1_hall_glass` | `ink` `paper` `sea_4` | 1,4 | light 24%, 4 rows no dark, 16 runs, 124 inner dark |
| 18 | `halls_18` | `i` | `bg1_hall_glass` | `ink` `paper` `sea_4` | 2,4 | light 11%, 4 rows no dark, 16 runs, 124 inner dark |
| 19 | `halls_19` | `j` | `bg1_hall_glass` | `ink` `paper` `sea_4` | 3,4 | light 13%, 4 rows no dark, 16 runs, 124 inner dark |
| 20 | `halls_20` | `k` | `bg1_hall_glass` | `ink` `paper` `sea_3` `sea_4` | 5,4 | light 9%, 0 rows no dark, 20 runs, 130 inner dark |
| 21 | `halls_21` | `l` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 7,4 | light 11%, 0 rows no dark, 16 runs, 42 inner dark |
| 22 | `halls_22` | `m` | `bg0_hall_wall` | `grey_5` `paper` | 8,4 | light 12%, 16 rows no dark, 0 runs, 0 inner dark |
| 23 | `halls_23` | `n` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 9,4 | light 11%, 0 rows no dark, 16 runs, 42 inner dark |
| 24 | `halls_24` | `o` | `bg1_hall_glass` | `ink` `paper` `sea_4` | 1,5 | light 23%, 10 rows no dark, 10 runs, 52 inner dark |
| 25 | `halls_25` | `p` | `bg1_hall_glass` | `ink` `paper` `sea_4` | 2,5 | light 3%, 10 rows no dark, 10 runs, 52 inner dark |
| 26 | `halls_26` | `q` | `bg1_hall_glass` | `ink` `paper` `sea_4` | 3,5 | light 11%, 10 rows no dark, 10 runs, 52 inner dark |
| 27 | `halls_27` | `r` | `bg1_hall_glass` | `ink` `paper` `sea_3` `sea_4` | 5,5 | light 3%, 0 rows no dark, 20 runs, 70 inner dark |
| 28 | `halls_28` | `s` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 7,5 | light 5%, 0 rows no dark, 17 runs, 48 inner dark |
| 29 | `halls_29` | `t` | `bg0_hall_wall` | `grey_4` `grey_5` | 8,5 | light 94%, 15 rows no dark, 1 runs, 14 inner dark |
| 30 | `halls_30` | `u` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 9,5 | light 5%, 0 rows no dark, 17 runs, 48 inner dark |
| 31 | `halls_31` | `v` | `bg1_hall_glass` | `paper` `sea_3` `sea_4` | 1,6 | light 19%, 8 rows no dark, 8 runs, 92 inner dark |
| 32 | `halls_32` | `w` | `bg1_hall_glass` | `paper` `sea_3` `sea_4` | 2,6 | light 6%, 8 rows no dark, 8 runs, 98 inner dark |
| 33 | `halls_33` | `x` | `bg1_hall_glass` | `paper` `sea_3` `sea_4` | 3,6 | light 9%, 8 rows no dark, 8 runs, 98 inner dark |
| 34 | `halls_34` | `y` | `bg1_hall_glass` | `paper` `sea_3` `sea_4` | 5,6 | light 12%, 4 rows no dark, 12 runs, 98 inner dark |
| 35 | `halls_35` | `z` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 7,6 | light 9%, 0 rows no dark, 16 runs, 42 inner dark |
| 36 | `halls_36` | `A` | `bg0_hall_wall` | `grey_5` `paper` | 8,6 | light 12%, 16 rows no dark, 0 runs, 0 inner dark |
| 37 | `halls_37` | `B` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 9,6 | light 12%, 0 rows no dark, 17 runs, 47 inner dark |
| 38 | `halls_38` | `C` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 0,7 | light 50%, 14 rows no dark, 2 runs, 14 inner dark |
| 39 | `halls_39` | `D` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 6,7 | light 56%, 0 rows no dark, 16 runs, 25 inner dark |
| 40 | `halls_40` | `E` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 7,7 | light 6%, 0 rows no dark, 17 runs, 48 inner dark |
| 41 | `halls_41` | `F` | `bg0_hall_wall` | `grey_4` `grey_5` | 8,7 | light 94%, 15 rows no dark, 1 runs, 14 inner dark |
| 42 | `halls_42` | `G` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 9,7 | light 6%, 0 rows no dark, 17 runs, 48 inner dark |
| 43 | `halls_43` | `H` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 0,8 | light 44%, 14 rows no dark, 2 runs, 14 inner dark |
| 44 | `halls_44` | `I` | `bg0_hall_wall` | `grey_4` `grey_5` `paper` | 6,8 | light 52%, 0 rows no dark, 16 runs, 25 inner dark |
| 45 | `halls_45` | `J` | `bg0_hall_wall` | `grey_4` `grey_5` | 7,8 | light 28%, 0 rows no dark, 16 runs, 152 inner dark |
| 46 | `halls_46` | `K` | `bg0_hall_wall` | `grey_4` `grey_5` | 8,8 | light 38%, 6 rows no dark, 10 runs, 140 inner dark |
| 47 | `halls_47` | `L` | `bg0_hall_wall` | `grey_4` `grey_5` | 9,8 | light 28%, 0 rows no dark, 16 runs, 152 inner dark |
| 48 | `halls_48` | `M` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 0,9 | light 19%, 4 rows no dark, 13 runs, 64 inner dark |
| 49 | `halls_49` | `N` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 1,9 | light 38%, 9 rows no dark, 7 runs, 57 inner dark |
| 50 | `halls_50` | `O` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 2,9 | light 26%, 4 rows no dark, 12 runs, 62 inner dark |
| 51 | `halls_51` | `P` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 3,9 | light 19%, 9 rows no dark, 7 runs, 58 inner dark |
| 52 | `halls_52` | `Q` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 4,9 | light 19%, 10 rows no dark, 6 runs, 56 inner dark |
| 53 | `halls_53` | `R` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 0,10 | light 23%, 1 rows no dark, 15 runs, 52 inner dark |
| 54 | `halls_54` | `S` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 1,10 | light 6%, 0 rows no dark, 16 runs, 14 inner dark |
| 55 | `halls_55` | `T` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 2,10 | light 16%, 1 rows no dark, 15 runs, 34 inner dark |
| 56 | `halls_56` | `U` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 3,10 | light 25%, 12 rows no dark, 4 runs, 42 inner dark |
| 57 | `halls_57` | `V` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 5,10 | light 25%, 11 rows no dark, 5 runs, 44 inner dark |
| 58 | `halls_58` | `W` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 12,10 | light 27%, 7 rows no dark, 10 runs, 51 inner dark |
| 59 | `halls_59` | `X` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 13,10 | light 25%, 8 rows no dark, 9 runs, 42 inner dark |
| 60 | `halls_60` | `Y` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 14,10 | light 25%, 7 rows no dark, 9 runs, 52 inner dark |
| 61 | `halls_61` | `Z` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 0,11 | light 35%, 1 rows no dark, 15 runs, 41 inner dark |
| 62 | `halls_62` | `.` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 1,11 | light 53%, 8 rows no dark, 8 runs, 26 inner dark |
| 63 | `halls_63` | `,` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 2,11 | light 50%, 15 rows no dark, 1 runs, 14 inner dark |
| 64 | `halls_64` | `:` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 3,11 | light 25%, 1 rows no dark, 15 runs, 53 inner dark |
| 65 | `halls_65` | `;` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 5,11 | light 33%, 0 rows no dark, 16 runs, 47 inner dark |
| 66 | `halls_66` | `~` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 6,11 | light 21%, 13 rows no dark, 3 runs, 42 inner dark |
| 67 | `halls_67` | `*` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 10,11 | light 33%, 0 rows no dark, 16 runs, 47 inner dark |
| 68 | `halls_68` | `+` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 12,11 | light 27%, 0 rows no dark, 20 runs, 47 inner dark |
| 69 | `halls_69` | `=` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 13,11 | light 22%, 0 rows no dark, 20 runs, 39 inner dark |
| 70 | `halls_70` | `#` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 14,11 | light 23%, 0 rows no dark, 16 runs, 53 inner dark |
| 71 | `halls_71` | `%` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 0,12 | light 12%, 0 rows no dark, 17 runs, 37 inner dark |
| 72 | `halls_72` | `@` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 1,12 | light 6%, 0 rows no dark, 16 runs, 28 inner dark |
| 73 | `halls_73` | `&` | `bg2_hall_floor` | `gold_2` `stone_2` | 2,12 | light 94%, 15 rows no dark, 1 runs, 0 inner dark |
| 74 | `halls_74` | `$` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 3,12 | light 22%, 0 rows no dark, 17 runs, 55 inner dark |
| 75 | `halls_75` | `?` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 5,12 | light 19%, 0 rows no dark, 16 runs, 36 inner dark |
| 76 | `halls_76` | `!` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 6,12 | light 2%, 14 rows no dark, 2 runs, 28 inner dark |
| 77 | `halls_77` | `^` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 10,12 | light 19%, 0 rows no dark, 16 runs, 36 inner dark |
| 78 | `halls_78` | `/` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 12,12 | light 25%, 0 rows no dark, 20 runs, 50 inner dark |
| 79 | `halls_79` | `|` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 13,12 | light 17%, 6 rows no dark, 13 runs, 40 inner dark |
| 80 | `halls_80` | `<` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 14,12 | light 22%, 0 rows no dark, 16 runs, 59 inner dark |
| 81 | `halls_81` | `>` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 5,13 | light 33%, 0 rows no dark, 16 runs, 47 inner dark |
| 82 | `halls_82` | `[` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 6,13 | light 21%, 13 rows no dark, 3 runs, 42 inner dark |
| 83 | `halls_83` | `]` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 10,13 | light 33%, 0 rows no dark, 16 runs, 47 inner dark |
| 84 | `halls_84` | `{` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 12,13 | light 23%, 4 rows no dark, 14 runs, 58 inner dark |
| 85 | `halls_85` | `}` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 13,13 | light 23%, 4 rows no dark, 14 runs, 55 inner dark |
| 86 | `halls_86` | `(` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 14,13 | light 22%, 4 rows no dark, 12 runs, 57 inner dark |
| 87 | `halls_87` | `)` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 0,14 | light 25%, 11 rows no dark, 5 runs, 56 inner dark |
| 88 | `halls_88` | `-` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 1,14 | light 25%, 10 rows no dark, 6 runs, 58 inner dark |
| 89 | `halls_89` | `_` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 5,14 | light 28%, 11 rows no dark, 5 runs, 56 inner dark |
| 90 | `halls_90` | ``` | `bg2_hall_floor` | `gold_2` `gold_4` `stone_2` | 7,14 | light 28%, 10 rows no dark, 6 runs, 58 inner dark |

## What was measured on the frame

| measure | value |
|---|---|
| distinct_colours | 9 |
| orphan_pixels | 0 |
| dither_patches | 0 |
| light_direction_correct | 5925 |
| light_direction_wrong | 652 |
| light_direction_ratio | 9.09 |
| palette_groups_spent | 3 |

## How to wire it

1. A tile's index i sits `floor(i / 8)` rows down and `i % 8` cells across the sheet.
2. Give each 16x16 area the palette the tile's own `palette` names, and no other.
3. The map's characters are the ones in this table; `tile_legend` names each one.
4. A sheet has to reach the build through `tools/sync_art.py` and the art manifest before the game can draw it. This card writes the sheet and the table; PP-SCENES-WIRE (t_a192fcc8) owns the wiring.

