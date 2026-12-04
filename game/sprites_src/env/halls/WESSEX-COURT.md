# WESSEX COURT TILES: the S1 approach sheet

Drawn by `tools/make_wessex_court.py` for card PP-INTRO (t_def3d8fc). Do not edit by hand: rerun the tool.

The sheet is `wessex_court_tiles.png`, 65 cells of 16 x 16 on a 16 wide grid, 65 tiles used.
The layout it cuts is `tools/wessex_court_layout.txt`; the map is `wessex_lane_montefiore_court`.

## Basis

Footprints and order: OpenStreetMap contributors, ODbL 1.0, `data/maps/osm/wessex_lane_montefiore_area.json`
(Overpass extract, 2026-11-20). Colours: `data/maps/osm/wessex_refs/`, two Geograph photographs under
CC BY-SA 2.0, each with its Commons metadata; the bridge from their pixels to a 2C02 entry is below.

Attribution, as the licence asks: *Montefiore halls of residence* by Hugh Venables (Geograph 1974863), and
*University of Southampton Halls of Residence, Swaythling* by Robin Stott (Geograph 4771489), both
CC BY-SA 2.0. Only their colours were measured; no pixel of either is in this sheet.

## Colours are roles, not hex

| role | 2C02 entry | hex | where it comes from |
|---|---|---|---|
| `blood_3` | $07 | #881400 | the dark brick around a window |
| `blood_4` | $17 | #e45c10 | the brick face, 17.3 percent of the building band of the photograph |
| `gold_2` | $18 | #ac7c00 | painted metal |
| `gold_4` | $28 | #f8b800 | the lit doorway and the sign lettering |
| `grey_3` | $2D | #787878 | the tarmac, 93.3 percent of the photograph's ground band |
| `grey_4` | $00 | #7c7c7c | concrete in shadow |
| `grey_5` | $10 | #bcbcbc | lit concrete and the kerb |
| `ink` | $0F | #000000 | the shared backdrop $0F |
| `moss_1` | $0A | #006800 | hedge shadow and the bin body |
| `moss_2` | $1A | #00a800 | the lawn |
| `moss_3` | $1B | #00a844 | the lit leaf |
| `paper` | $20 | #f8f8f8 | window frames, white paint, the sign plate |
| `sea_1` | $0C | #004058 | the deep shade: joints, glass in shadow |
| `sea_3` | $21 | #3cbcfc | the sky in the glass of a window |
| `stone_2` | $08 | #503000 | the mortar and the dark wood |

The sheet spends 14 of the 25 colours a screen may carry (spec 13).

## The tiles

| # | char | name | plane | solid | roles |
|---|---|---|---|---|---|
| 0 | `0` | `hedge_1` | ground | yes | `moss_1` `moss_2` `moss_3` |
| 1 | `1` | `hedge_0` | ground | yes | `moss_1` `moss_2` `moss_3` |
| 2 | `2` | `fence_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 3 | `3` | `roof_ridge_1` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 4 | `4` | `roof_ridge_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 5 | `5` | `pavement_0` | ground | no | `grey_4` `grey_5` `sea_1` |
| 6 | `6` | `pavement_2` | ground | no | `grey_4` `grey_5` `sea_1` |
| 7 | `7` | `lawn_2` | ground | no | `moss_1` `moss_2` `moss_3` |
| 8 | `8` | `lawn_0` | ground | no | `moss_1` `moss_2` `moss_3` |
| 9 | `9` | `lawn_1` | ground | no | `moss_1` `moss_2` `moss_3` |
| 10 | `a` | `roof_0` | ground | yes | `grey_3` `grey_4` `sea_1` |
| 11 | `b` | `roof_1` | ground | yes | `grey_3` `grey_4` `sea_1` |
| 12 | `c` | `bin_store_0` | ground | yes | `grey_3` `grey_4` `sea_1` |
| 13 | `d` | `bin_0` | ground | yes | `grey_4` `moss_1` `moss_2` |
| 14 | `e` | `tree_1` | above | yes | `moss_2` `moss_3` `stone_2` |
| 15 | `f` | `eave_0` | ground | yes | `grey_4` `grey_5` `paper` |
| 16 | `g` | `brick_wall_1` | ground | yes | `blood_3` `blood_4` `stone_2` |
| 17 | `h` | `brick_window_0` | ground | yes | `blood_3` `paper` `sea_3` |
| 18 | `i` | `brick_wall_2` | ground | yes | `blood_3` `blood_4` `stone_2` |
| 19 | `j` | `entrance_door_1` | ground | no | `gold_4` `paper` `sea_1` |
| 20 | `k` | `brick_window_1` | ground | yes | `blood_3` `paper` `sea_3` |
| 21 | `l` | `brick_wall_0` | ground | yes | `blood_3` `blood_4` `stone_2` |
| 22 | `m` | `court_paving_2` | ground | no | `grey_4` `grey_5` `sea_1` |
| 23 | `n` | `court_paving_0` | ground | no | `grey_4` `grey_5` `sea_1` |
| 24 | `o` | `sign_board_0` | above | yes | `gold_4` `grey_5` `paper` |
| 25 | `p` | `canopy_0` | above | no | `grey_5` `paper` `sea_1` |
| 26 | `q` | `bike_rack_0` | ground | yes | `grey_3` `grey_5` |
| 27 | `r` | `court_paving_1` | ground | no | `grey_4` `grey_5` `sea_1` |
| 28 | `s` | `sign_post_0` | ground | yes | `grey_4` `grey_5` `stone_2` |
| 29 | `t` | `lamp_0` | above | yes | `grey_5` `moss_2` `paper` |
| 30 | `u` | `tree_0` | above | yes | `moss_2` `moss_3` `stone_2` |
| 31 | `v` | `bay_line_0` | ground | no | `grey_3` `grey_4` `paper` |
| 32 | `w` | `tarmac_2` | ground | no | `grey_3` `grey_4` |
| 33 | `x` | `tarmac_1` | ground | no | `grey_3` `grey_4` |
| 34 | `y` | `tarmac_0` | ground | no | `grey_3` `grey_4` `sea_1` |
| 35 | `z` | `bay_divider_0` | ground | no | `grey_3` `grey_4` `paper` |
| 36 | `A` | `gate_post_0` | ground | yes | `blood_4` `grey_3` `paper` |
| 37 | `B` | `gate_leaf_0` | ground | yes | `blood_4` `grey_3` `paper` |
| 38 | `C` | `bollard_0` | ground | yes | `gold_4` `grey_3` `grey_5` |
| 39 | `D` | `permit_sign_0` | ground | yes | `gold_4` `grey_5` `paper` |
| 40 | `E` | `tactile_0` | ground | no | `gold_4` `grey_4` |
| 41 | `F` | `car_green_estate_0_0_0` | ground | yes | `grey_3` `moss_2` `sea_1` |
| 42 | `G` | `car_green_estate_1_0_0` | ground | yes | `grey_3` `moss_2` `sea_1` |
| 43 | `H` | `car_green_estate_0_1_0` | ground | yes | `grey_3` `moss_2` `sea_1` |
| 44 | `I` | `car_green_estate_1_1_0` | ground | yes | `grey_3` `moss_2` `sea_1` |
| 45 | `J` | `car_green_estate_0_2_0` | ground | yes | `grey_3` `moss_2` `sea_1` |
| 46 | `K` | `car_green_estate_1_2_0` | ground | yes | `grey_3` `moss_2` `sea_1` |
| 47 | `L` | `car_white_hatch_0_0_0` | ground | yes | `grey_3` `paper` `sea_1` |
| 48 | `M` | `car_white_hatch_1_0_0` | ground | yes | `grey_3` `paper` `sea_1` |
| 49 | `N` | `car_white_hatch_0_1_0` | ground | yes | `grey_3` `paper` `sea_1` |
| 50 | `O` | `car_white_hatch_1_1_0` | ground | yes | `grey_3` `paper` `sea_1` |
| 51 | `P` | `car_white_hatch_0_2_0` | ground | yes | `grey_3` `paper` `sea_1` |
| 52 | `Q` | `car_white_hatch_1_2_0` | ground | yes | `grey_3` `paper` `sea_1` |
| 53 | `R` | `car_red_hatch_0_0_0` | ground | yes | `blood_4` `grey_3` `sea_1` |
| 54 | `S` | `car_red_hatch_1_0_0` | ground | yes | `blood_4` `grey_3` `sea_1` |
| 55 | `T` | `car_red_hatch_0_1_0` | ground | yes | `blood_4` `grey_3` `sea_1` |
| 56 | `U` | `car_red_hatch_1_1_0` | ground | yes | `blood_4` `grey_3` `sea_1` |
| 57 | `V` | `car_red_hatch_0_2_0` | ground | yes | `blood_4` `grey_3` `sea_1` |
| 58 | `W` | `car_red_hatch_1_2_0` | ground | yes | `blood_4` `grey_3` `sea_1` |
| 59 | `X` | `car_silver_saloon_0_0_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 60 | `Y` | `car_silver_saloon_1_0_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 61 | `Z` | `car_silver_saloon_0_1_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 62 | `.` | `car_silver_saloon_1_1_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 63 | `,` | `car_silver_saloon_0_2_0` | ground | yes | `grey_3` `grey_5` `sea_1` |
| 64 | `:` | `car_silver_saloon_1_2_0` | ground | yes | `grey_3` `grey_5` `sea_1` |

A tile draws at most three colours besides the backdrop; the cut refuses a fourth, so the
NES attribute rule is a build error and not a review note.
