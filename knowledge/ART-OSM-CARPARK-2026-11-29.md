# Intro car park from OpenStreetMap (2026-11-29)

Source data: data/maps/osm/montefiore_parking_2026-11-29.json (Montefiore halls, Wessex Lane, Southampton).

## OSM elements and how each is drawn

| OSM element | Meaning | In the room |
|---|---|---|
| way 133410532 | surface car park, perpendicular bays on ONE side of the Wessex Crescent aisle | one bank of ten 3 tile bays (rows 15 to 17) on the south side only, a 6 row aisle (rows 9 to 14) |
| node 12037472793 | swing gate at the entrance | gate glyphs G and I at x 1, rows 10 to 13, across a hedge opening at x 0 (red and white leaf) |
| nodes 1639139390, 14287705542, 14287705543 | bollards | glyph B, two on the kerb row (x 11 and x 20); the third is not drawn (room width) |
| node 1650528512 | lowered kerb with tactile paving | glyph +, two tiles (x 14 to 15, row 8) on the path from the reception door |
| dormitory blocks set back across a lawn | halls building | unchanged: building rows 1 to 5, lawn row 7, door at x 15 to 16 |

Permit holders sign: glyph P at x 4, row 8, by the gate.

## Layout decisions

- The pair start (15,14), Konrad (14,14) and the walk north to y 10 and back run through the open aisle; spawns start (15,14) and from_reception (15,7) are unchanged and walkable.
- Bays are south of the aisle so the walk path never meets a car. Konrad's green estate is in the bay at x 14 to 15, directly south of where the pair stands.
- Cars: 4 designs as 2x3 tile blocks (green estate, white hatchback, red hatchback with sunroof, silver saloon), ten bays, two empty.
- Tiles live on the shared sheet wessex_court_tiles, appended after the court's 35 tiles (65 in all) via EXTRA_GLYPHS in tools/make_wessex_court.py, so no court gid moved. They use only roles the car park already spends (14 sheet roles plus text and dim = 16 names, the cap) and at most 3 colours besides ink per tile (checked by verify_extras).

## Uriel (Urien in the scene)

s0_carpark has him calling from the reception door (c_urien_call, c_urien_plea, c_urien_one_bag) after the cut to black. He is now spawned during the black at (16,6) (actor name urien); pp_world_actor_sheet maps urien and uriel to uriel_ow_v2 (macro PP_URIEL_SHEET). He stands still facing down; he does not leave before the scene's final fade.

## Regenerating

python -I tools/make_wessex_court.py; python -I tools/make_car_park.py --relayout (only if build_layout changed); python -I tools/make_car_park.py; python -I tools/sync_data.py; python -I tools/sync_art.py. Add --check to each.
